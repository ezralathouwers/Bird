"""Compile the actual Foundation-only nature model and exercise its reverse index.

UIKit screens still require an iOS build. Small catalog/habitat boundaries are
stubbed here; the production model, JSON decoding and reverse lookup are real.
"""
from pathlib import Path
import shutil, subprocess, tempfile

ROOT=Path(__file__).resolve().parents[1]

def run():
    compiler=shutil.which('swiftc')
    if not compiler: raise SystemExit('swiftc is required; run on verification CI or a Mac.')
    with tempfile.TemporaryDirectory() as temp:
        folder=Path(temp)
        for name in ['NatureFoods.json','WorldSpeciesCatalog.json','NatureElements.json']:
            shutil.copyfile(ROOT/'BirdingCompanion/Resources'/name,folder/name)
        model=folder/'NatureElement.swift';shutil.copyfile(ROOT/'BirdingCompanion/Models/NatureElement.swift',model)
        main=folder/'main.swift'
        main.write_text('''import Foundation
struct Species: Sendable { let id: String; var artworkKey: String { id.replacingOccurrences(of: ":", with: "-") } }
struct HabitatArtworkRegion: Codable, Equatable, Sendable {
    let x: Double; let y: Double; let width: Double; let height: Double
    var isValid: Bool { [x,y,width,height].allSatisfy(\\.isFinite) && x >= 0 && y >= 0 && width > 0 && height > 0 && x + width <= 1 && y + height <= 1 }
}
struct HabitatScene: Sendable { let id: String }
struct Assignment: Sendable { let speciesID: String; let reviewStatus: String; let primarySceneID: String; let secondarySceneIDs: [String] }
enum HabitatSceneCatalog {
    static let assignments: [Assignment] = []
    static let scenes: [HabitatScene] = []
}
enum SpeciesGuideCatalog {
    static let knownIDs: Set<String> = {
        let data = try! Data(contentsOf: Bundle.main.url(forResource: "WorldSpeciesCatalog", withExtension: "json")!)
        let rows = try! JSONSerialization.jsonObject(with: data) as! [[String:Any]]
        return Set(rows.compactMap { $0["id"] as? String })
    }()
    static func species(id: String) -> Species? { knownIDs.contains(id) ? Species(id: id) : nil }
}
let plants=NatureCatalog.elements
precondition(plants.count == 130, "production plant decoder must accept legacy and new entries")
precondition(plants.filter { $0.artworkAtlas != nil }.count == 100)
precondition(plants.filter { $0.artworkAtlas == nil }.count == 30)
precondition(plants.reduce(0) { $0 + $1.relations.count } == 349)
let seen: Set<String> = ["nature:quercus-robur"]
precondition(NatureCatalog.results(query: "oak", filter: .seen, seenIDs: seen).map(\\.id) == ["nature:quercus-robur"])
precondition(NatureCatalog.results(query: "schietwilg", filter: .unseen, seenIDs: seen).count == 1)
let legacy = plants.first { $0.id == "nature:quercus-robur" }!
precondition(legacy.atlasArtworkName == "nature-quercus-robur-atlas")
let newPlant = plants.first { $0.id == "nature:castanea-sativa" }!
precondition(newPlant.atlasArtworkName == "nature-v11-castanea-sativa")
for plant in plants {
    for link in plant.relations {
        precondition(SpeciesGuideCatalog.knownIDs.contains(link.speciesID))
        precondition(NatureCatalog.forBird(link.speciesID).contains { $0.id == plant.id })
    }
}
let foods=NatureContextCatalog.foods
precondition(foods.count == 24, "production JSON decoder must load all 24 groups")
var checks=0
for food in foods {
    for id in food.speciesIDs {
        precondition(NatureContextCatalog.foods(for: id).contains { $0.id == food.id }, "reverse index missing membership")
        checks += 1
    }
}
precondition(checks == 19737)
precondition(NatureContextCatalog.foods(for: "does-not-exist").isEmpty)
let sources=NatureContextCatalog.foodSources
precondition(Set(sources.map(\\.url)).count == sources.count, "central sources must be unique")
let before=[NatureSeenRecord(id: "nature:quercus-robur", seenAt: Date(timeIntervalSince1970: 123))]
try NatureSeenRecord.validate(before)
let encoded = try JSONEncoder().encode(before)
let decoded = try JSONDecoder().decode([NatureSeenRecord].self, from: encoded)
precondition(decoded == before)
print("Production nature model: 130 plants, 349 plant links, legacy/new atlas lookup, 24 foods, 19737 food links and seen roundtrip passed")
''')
        def extract(source, marker):
            start=source.index(marker); brace=source.index('{',start); depth=1; end=brace+1
            while depth:
                depth += (source[end]=='{') - (source[end]=='}'); end+=1
            return source[start:end]
        media=extract((ROOT/'BirdingCompanion/Models/Species.swift').read_text(),'enum SpeciesMediaRole:')
        layout=extract((ROOT/'BirdingCompanion/Features/SpeciesGuide/SpeciesComponents.swift').read_text(),'static func containsFullDynamic(')
        assertions='\nlet macaw=Species(id:"birdnet-v3:BN00755")\nprecondition(SpeciesMediaRole.dynamic.assetName(for:macaw)=="birdnet-v3-BN00755-dynamic-v9")\nfor role in [SpeciesMediaRole.classic,.front,.rear,.flight] {\n precondition(role.assetName(for:macaw)==macaw.artworkKey+"-"+role.rawValue)\n}\nprecondition(SpeciesMediaRole.dynamic.assetName(for:Species(id:"birdnet-v3:BN02906"))=="birdnet-v3-BN02906-dynamic-v5")\nprecondition(SpeciesMediaRole.dynamic.assetName(for:Species(id:"birdnet-v3:BN08959"))=="birdnet-v3-BN08959-dynamic-v6")\nprecondition(VerifiedLayout.containsFullDynamic(speciesID:macaw.id))\nprecondition(!VerifiedLayout.containsFullDynamic(speciesID:"unknown"))\nprecondition(plants.first { $0.id == "nature:quercus-petraea" }!.atlasArtworkName == "nature-v9-atlas-01")\nprecondition(plants.first { $0.id == "nature:acer-platanoides" }!.atlasArtworkName == "nature-v10-atlas-01")\nprint("Production retained macaw media selection and new plant atlas passed")\n'
        main.write_text(main.read_text()+'\n'+media+'\nenum VerifiedLayout { '+layout+' }\n'+assertions)
        binary=folder/'verify'
        subprocess.run([compiler,str(model),str(main),'-o',str(binary)],check=True)
        subprocess.run([str(binary)],check=True)

if __name__=='__main__':run()
