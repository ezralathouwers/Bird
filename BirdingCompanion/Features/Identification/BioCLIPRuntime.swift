import Foundation
import CoreML
import CryptoKit
import ZIPFoundation
import Accelerate
import UIKit
import ImageIO

struct BioCLIPAssets: Decodable {
    let modelURL: URL
    let packURL: URL
    let modelSHA256: String
    let packSHA256: String
    let labelsSHA256: String
}

enum PhotoRuntimeError: LocalizedError {
    case assets, download, checksum, schema
    var errorDescription: String? {
        switch self {
        case .assets: "De fotoherkenningsgegevens ontbreken in deze appversie."
        case .download: "Het fotomodel kon niet worden gedownload. De eerste keer is internet nodig (ongeveer 297 MB)."
        case .checksum: "De fotoherkenningsbestanden konden niet worden geverifieerd. Probeer het opnieuw."
        case .schema: "Het fotomodel kon niet worden geladen op dit apparaat."
        }
    }
}

// Cosine similarity is not a calibrated probability. Close competitors produce
// tentative suggestions; a clear non-bird/unsupported-bird winner still abstains.
enum PhotoSimilarity {
    static func normalized(_ input: [Float]) -> [Float]? {
        guard !input.isEmpty, input.allSatisfy(\.isFinite) else { return nil }
        let norm = sqrt(input.reduce(Float(0)) { $0 + $1 * $1 })
        guard norm.isFinite, norm > 0 else { return nil }
        return input.map { $0 / norm }
    }
    static func accepted(_ scores: [(String?, Float)], unmappedBirdScores: [Float] = [],
                         minimum: Float = 0.20) -> [(String, Float)] {
        let valid = scores.filter { $0.1.isFinite && (-1.001...1.001).contains($0.1) }
        let rejection = valid.filter { $0.0 == nil }.map(\.1).max() ?? -1
        var best: [String: Float] = [:]
        for (id, score) in valid {
            guard let id else { continue }
            best[id] = max(best[id] ?? -1, score)
        }
        let ranked = best.sorted { $0.value == $1.value ? $0.key < $1.key : $0.value > $1.value }
        let unsupported = unmappedBirdScores.filter { $0.isFinite && (-1.001...1.001).contains($0) }.max() ?? -1
        guard let first = ranked.first, first.value >= minimum,
              first.value >= rejection - 0.03, first.value >= unsupported - 0.04 else { return [] }
        return ranked.filter { $0.value >= minimum && $0.value >= first.value - 0.08 &&
            $0.value >= rejection - 0.03 && $0.value >= unsupported - 0.04 }
            .prefix(5).map { ($0.key, $0.value) }
    }
    static func tentative(_ similarity: Float, competing: Float) -> Bool {
        similarity < 0.25 || similarity < competing + 0.025
    }
}

actor BioCLIPPhotoService: PhotoIdentificationService {
    private var model: MLModel?
    private var vectors: [Float] = []
    private var labels: [String?] = []
    private var birdRows: [Bool] = []
    private var preparation: Task<Void, Error>?

    // The synchronous scope selects Core ML's synchronous overload and keeps
    // the non-Sendable model and feature provider on this service actor.
    private func predict(model: MLModel, input: any MLFeatureProvider) throws -> any MLFeatureProvider {
        try model.prediction(from: input)
    }

    func identify(photo: Data) async throws -> [IdentificationCandidate] {
        // Reject unreadable images before any model download or compilation.
        try Task.checkCancellation()
        let pixels = try Self.pixels(photo)
        try await prepare()
        try Task.checkCancellation()
        // Keep the user's full crop first. Only an abstention tries one bounded
        // tighter center crop; never pool unrelated scores from different views.
        let normal = try identifyCrop(pixels: pixels)
        if !normal.isEmpty { return normal }
        try Task.checkCancellation()
        return try identifyCrop(pixels: Self.pixels(photo, zoom: 1.25))
    }

    private func identifyCrop(pixels: MLMultiArray) throws -> [IdentificationCandidate] {
        guard let model else { throw PhotoRuntimeError.schema }
        let result = try predict(model: model, input: MLDictionaryFeatureProvider(dictionary: ["pixels": MLFeatureValue(multiArray: pixels)]))
        try Task.checkCancellation()
        guard let output = result.featureValue(for: "embedding")?.multiArrayValue, output.count == 768,
              let embedding = PhotoSimilarity.normalized((0..<768).map { output[$0].floatValue }) else { throw PhotoRuntimeError.schema }
        var scores: [(String?, Float)] = []
        var unmappedBirdScores: [Float] = []
        vectors.withUnsafeBufferPointer { all in
            embedding.withUnsafeBufferPointer { image in
                for row in labels.indices {
                    var similarity: Float = 0
                    vDSP_dotpr(all.baseAddress! + row * 768, 1, image.baseAddress!, 1, &similarity, 768)
                    if labels[row] == nil && birdRows[row] {
                        unmappedBirdScores.append(similarity)
                    } else {
                        scores.append((labels[row], similarity))
                    }
                }
            }
        }
        try Task.checkCancellation()
        let competitor = (scores.filter { $0.0 == nil }.map(\.1) + unmappedBirdScores).filter(\.isFinite).max() ?? -1
        return PhotoSimilarity.accepted(scores, unmappedBirdScores: unmappedBirdScores).compactMap { id, similarity in
            guard let species = SpeciesGuideCatalog.species(id: id),
                  SpeciesGuideCatalog.record(id: id)?.isExtinct != true else { return nil }
            return IdentificationCandidate(species: species, score: Double(min(1, max(0, (similarity + 1) / 2))),
                isTentative: PhotoSimilarity.tentative(similarity, competing: competitor))
        }
    }

    private func prepare() async throws {
        if model != nil { return }
        if let preparation { return try await preparation.value }
        let task = Task { try await self.install() }
        preparation = task
        defer { preparation = nil }
        try await task.value
    }

    private func install() async throws {
        guard let configURL = Bundle.main.url(forResource: "BioCLIPAssets", withExtension: "json"),
              let labelsURL = Bundle.main.url(forResource: "BioCLIPLabels", withExtension: "json") else { throw PhotoRuntimeError.assets }
        let config = try JSONDecoder().decode(BioCLIPAssets.self, from: Data(contentsOf: configURL))
        let labelData = try Data(contentsOf: labelsURL)
        guard Self.hash(labelData) == config.labelsSHA256 else { throw PhotoRuntimeError.checksum }
        let decoded = try JSONDecoder().decode([String?].self, from: labelData)
        guard decoded.count == 15331, decoded.compactMap({ $0 }).allSatisfy({ SpeciesGuideCatalog.species(id: $0) != nil }) else { throw PhotoRuntimeError.schema }
        let root = URL.applicationSupportDirectory.appendingPathComponent("BirdingCompanion/Models/BioCLIP2", isDirectory: true)
        try FileManager.default.createDirectory(at: root, withIntermediateDirectories: true)
        var excluded = root; var values = URLResourceValues(); values.isExcludedFromBackup = true
        try excluded.setResourceValues(values)
        let packURL = root.appendingPathComponent("labels.fpack")
        try await Self.download(config.packURL, to: packURL, sha256: config.packSHA256)
        let compiled = root.appendingPathComponent("image.mlmodelc", isDirectory: true)
        let marker = root.appendingPathComponent("image-sha256.txt")
        if !FileManager.default.fileExists(atPath: compiled.path) || (try? String(contentsOf: marker, encoding: .utf8)) != config.modelSHA256 {
            let archive = root.appendingPathComponent("image.zip")
            try await Self.download(config.modelURL, to: archive, sha256: config.modelSHA256)
            let scratch = root.appendingPathComponent(UUID().uuidString, isDirectory: true)
            defer { try? FileManager.default.removeItem(at: scratch) }
            try FileManager.default.unzipItem(at: archive, to: scratch)
            let package = scratch.appendingPathComponent("bioclip2_image.mlpackage", isDirectory: true)
            let temporary = try await MLModel.compileModel(at: package)
            defer { try? FileManager.default.removeItem(at: temporary) }
            try Task.checkCancellation()
            if FileManager.default.fileExists(atPath: compiled.path) { try FileManager.default.removeItem(at: compiled) }
            try FileManager.default.moveItem(at: temporary, to: compiled)
            try config.modelSHA256.write(to: marker, atomically: true, encoding: .utf8)
            try? FileManager.default.removeItem(at: archive)
        }
        let options = MLModelConfiguration(); options.computeUnits = .all
        let loaded = try MLModel(contentsOf: compiled, configuration: options)
        guard loaded.modelDescription.inputDescriptionsByName["pixels"]?.multiArrayConstraint?.dataType == .float16,
              loaded.modelDescription.inputDescriptionsByName["pixels"]?.multiArrayConstraint?.shape.map(\.intValue) == [1, 3, 224, 224],
              loaded.modelDescription.outputDescriptionsByName["embedding"]?.multiArrayConstraint?.shape.map(\.intValue) == [1, 768] else { throw PhotoRuntimeError.schema }
        let data = try Data(contentsOf: packURL)
        guard data.count > 8, Array(data.prefix(4)) == [70, 80, 75, 49] else { throw PhotoRuntimeError.schema }
        let headerSize = (0..<4).reduce(0) { $0 | Int(data[4 + $1]) << (8 * $1) }
        guard headerSize > 0, headerSize <= data.count - 8,
              let header = try JSONSerialization.jsonObject(with: data.subdata(in: 8..<(8 + headerSize))) as? [String: Any],
              header["rows"] as? Int == decoded.count, header["dim"] as? Int == 768,
              let taxonomy = header["labels"] as? [[String]], taxonomy.count == decoded.count,
              taxonomy.allSatisfy({ $0.count >= 7 }),
              header["dtype"] as? String == "f16", data.count - 8 - headerSize == decoded.count * 768 * 2 else { throw PhotoRuntimeError.schema }
        var matrix: [Float] = []; matrix.reserveCapacity(decoded.count * 768)
        let start = 8 + headerSize
        for row in decoded.indices {
            let vector = (0..<768).map { column -> Float in
                let offset = start + (row * 768 + column) * 2
                return Float(Float16(bitPattern: UInt16(data[offset]) | UInt16(data[offset + 1]) << 8))
            }
            guard let normalized = PhotoSimilarity.normalized(vector) else { throw PhotoRuntimeError.schema }
            matrix.append(contentsOf: normalized)
        }
        vectors = matrix; labels = decoded; birdRows = taxonomy.map { $0[2] == "Aves" }; model = loaded
    }

    private static func hash(_ data: Data) -> String { SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined() }
    private static func fileHash(_ url: URL) throws -> String {
        let handle = try FileHandle(forReadingFrom: url); defer { try? handle.close() }
        var digest = SHA256()
        while let data = try handle.read(upToCount: 1024 * 1024), !data.isEmpty { digest.update(data: data) }
        return digest.finalize().map { String(format: "%02x", $0) }.joined()
    }
    private static func download(_ source: URL, to target: URL, sha256: String) async throws {
        if FileManager.default.fileExists(atPath: target.path), try fileHash(target) == sha256 { return }
        var request = URLRequest(url: source); request.timeoutInterval = 600
        let downloaded: URL; let response: URLResponse
        do { (downloaded, response) = try await URLSession.shared.download(for: request) }
        catch { throw PhotoRuntimeError.download }
        defer { try? FileManager.default.removeItem(at: downloaded) }
        guard (response as? HTTPURLResponse)?.statusCode == 200 else { throw PhotoRuntimeError.download }
        guard try fileHash(downloaded) == sha256 else { throw PhotoRuntimeError.checksum }
        if FileManager.default.fileExists(atPath: target.path) { try FileManager.default.removeItem(at: target) }
        try FileManager.default.moveItem(at: downloaded, to: target)
    }

    // Decode a bounded thumbnail and draw with orientation applied before RGB
    // conversion. Match CLIP's center crop, RGB channels, and mean/std exactly.
    static func pixels(_ photo: Data, zoom: CGFloat = 1) throws -> MLMultiArray {
        guard let source = CGImageSourceCreateWithData(photo as CFData, nil),
              let image = CGImageSourceCreateThumbnailAtIndex(source, 0, [
                kCGImageSourceCreateThumbnailFromImageAlways: true,
                kCGImageSourceCreateThumbnailWithTransform: true,
                kCGImageSourceThumbnailMaxPixelSize: 2048
              ] as CFDictionary) else { throw IdentificationError.invalidPhoto }
        var bytes = [UInt8](repeating: 0, count: 224 * 224 * 4)
        let drawn = bytes.withUnsafeMutableBytes { buffer -> Bool in
            guard let context = CGContext(data: buffer.baseAddress, width: 224, height: 224, bitsPerComponent: 8,
                bytesPerRow: 224 * 4, space: CGColorSpace(name: CGColorSpace.sRGB)!,
                bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue | CGBitmapInfo.byteOrder32Big.rawValue) else { return false }
            context.interpolationQuality = .high
            // Copy CGImage raster rows directly. A UIKit view-coordinate flip
            // would vertically mirror the RGB tensor sent to the encoder.
            context.setFillColor(red: 1, green: 1, blue: 1, alpha: 1)
            context.fill(CGRect(x: 0, y: 0, width: 224, height: 224))
            let scale = 224 * min(1.25, max(1, zoom)) / CGFloat(min(image.width, image.height))
            let width = CGFloat(image.width) * scale, height = CGFloat(image.height) * scale
            context.draw(image, in: CGRect(x: (224 - width) / 2, y: (224 - height) / 2, width: width, height: height))
            return true
        }
        guard drawn else { throw IdentificationError.invalidPhoto }
        let result = try MLMultiArray(shape: [1, 3, 224, 224], dataType: .float16)
        let mean: [Float] = [0.48145466, 0.4578275, 0.40821073]
        let std: [Float] = [0.26862954, 0.26130258, 0.27577711]
        for channel in 0..<3 {
            for pixel in 0..<(224 * 224) {
                result[channel * 224 * 224 + pixel] = NSNumber(value: (Float(bytes[pixel * 4 + channel]) / 255 - mean[channel]) / std[channel])
            }
        }
        return result
    }
}
