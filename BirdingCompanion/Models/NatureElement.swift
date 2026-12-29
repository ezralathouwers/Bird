import Foundation

struct NatureSeenRecord: Codable, Equatable, Sendable, Identifiable {
    let id: String
    let seenAt: Date

    static func validate(_ records: [NatureSeenRecord]) throws {
        guard Set(records.map(\.id)).count == records.count else { throw CocoaError(.fileReadCorruptFile) }
        for record in records {
            guard record.id.range(of: "^nature:[a-z0-9-]{1,100}$", options: .regularExpression) != nil,
                  record.seenAt.timeIntervalSince1970.isFinite else { throw CocoaError(.fileReadCorruptFile) }
        }
    }
}

struct NatureSource: Codable, Equatable, Sendable {
    let title: String
    let url: URL
}

struct NatureSeason: Codable, Equatable, Sendable {
    let title: String
    let months: [Int]
    let detail: String
}

struct NatureRelation: Codable, Equatable, Sendable, Identifiable {
    let speciesID: String
    let kind: String
    let months: [Int]
    let detail: String
    var id: String { speciesID + ":" + kind }
}

struct NatureArtworkRegions: Codable, Equatable, Sendable {
    let leaf: HabitatArtworkRegion
    let dynamic: HabitatArtworkRegion
    let study: HabitatArtworkRegion
}

struct NatureElement: Codable, Equatable, Sendable, Identifiable {
    let id: String
    let dutchName: String
    let englishName: String
    let scientificName: String
    let aliases: [String]
    let category: String
    let summary: String
    let distributionSummary: String?
    let artworkRegions: NatureArtworkRegions?
    let artworkAtlas: String?
    let recognition: [String]
    let confusion: String
    let seasons: [NatureSeason]
    let relations: [NatureRelation]
    let sources: [NatureSource]
    var artworkName: String { id.replacingOccurrences(of: ":", with: "-") }
    var atlasArtworkName: String { artworkAtlas ?? artworkName + "-atlas" }
    var leafArtworkName: String { artworkName + "-leaf" }
    var dynamicArtworkName: String { artworkName + "-dynamic" }
    var overviewArtworkNames: [String] { [dynamicArtworkName, artworkName] }
}

enum NatureSeenFilter: String, CaseIterable {
    case all = "Alles", seen = "Gezien", unseen = "Nog niet gezien"
}

enum NatureCatalog {
    static let elements: [NatureElement] = {
        guard let url = Bundle.main.url(forResource: "NatureElements", withExtension: "json"),
              let data = try? Data(contentsOf: url),
              let entries = try? JSONDecoder().decode([NatureElement].self, from: data),
              Set(entries.map(\.id)).count == entries.count else { return [] }
        return entries.sorted { $0.dutchName.localizedStandardCompare($1.dutchName) == .orderedAscending }
    }()

    static func results(query: String, filter: NatureSeenFilter, seenIDs: Set<String>,
                        in elements: [NatureElement] = NatureCatalog.elements) -> [NatureElement] {
        let needle = query.trimmingCharacters(in: .whitespacesAndNewlines)
        return elements.filter { plant in
            let seen = seenIDs.contains(plant.id)
            guard filter == .all || (filter == .seen ? seen : !seen) else { return false }
            return needle.isEmpty || ([plant.dutchName, plant.englishName, plant.scientificName] + plant.aliases)
                .contains { $0.range(of: needle, options: [.caseInsensitive, .diacriticInsensitive]) != nil }
        }
    }

    static func forBird(_ id: String) -> [NatureElement] {
        elements.filter { $0.relations.contains { $0.speciesID == id } }
    }
}


enum NatureCategory: String, CaseIterable {
    case plants, food, habitats
    var label: String {
        switch self {
        case .plants: "Bomen en planten"
        case .food: "Voeding"
        case .habitats: "Leefomgevingen"
        }
    }
}

struct NatureFood: Codable, Sendable, Identifiable {
    let id: String
    let name: String
    let summary: String
    let speciesIDs: [String]
    let icon: String
    let sources: [NatureSource]
    let artworkAsset: String?
    let artworkRegion: HabitatArtworkRegion?
    var artworkName: String { artworkAsset ?? id.replacingOccurrences(of: ":", with: "-") }
}

enum NatureContextCatalog {
    static let foods: [NatureFood] = {
        guard let url = Bundle.main.url(forResource: "NatureFoods", withExtension: "json"),
              let data = try? Data(contentsOf: url),
              let foods = try? JSONDecoder().decode([NatureFood].self, from: data),
              Set(foods.map(\.id)).count == foods.count,
              foods.allSatisfy({ food in Set(food.speciesIDs).count == food.speciesIDs.count &&
                  (food.artworkRegion?.isValid ?? true) && food.speciesIDs.allSatisfy { SpeciesGuideCatalog.species(id: $0) != nil } }) else { return [] }
        return foods.sorted { $0.name.localizedStandardCompare($1.name) == .orderedAscending }
    }()
    private static let foodsBySpecies: [String: [NatureFood]] = {
        var index: [String: [NatureFood]] = [:]
        for food in foods {
            for id in food.speciesIDs { index[id, default: []].append(food) }
        }
        return index
    }()
    static var foodSources: [NatureSource] {
        var seen = Set<URL>()
        return foods.flatMap(\.sources).filter { seen.insert($0.url).inserted }
            .sorted { $0.title.localizedStandardCompare($1.title) == .orderedAscending }
    }
    static func foods(for speciesID: String) -> [NatureFood] { foodsBySpecies[speciesID] ?? [] }
    static func habitats(for speciesID: String) -> [HabitatScene] {
        guard let assignment = HabitatSceneCatalog.assignments.first(where: { $0.speciesID == speciesID }),
              ["source-derived", "source-checked"].contains(assignment.reviewStatus) else { return [] }
        return ([assignment.primarySceneID] + assignment.secondarySceneIDs).compactMap { id in
            HabitatSceneCatalog.scenes.first { $0.id == id }
        }
    }
    static func matches(_ query: String, values: [String]) -> Bool {
        let needle = query.trimmingCharacters(in: .whitespacesAndNewlines)
        return needle.isEmpty || values.contains { $0.range(of: needle, options: [.caseInsensitive, .diacriticInsensitive]) != nil }
    }
}
