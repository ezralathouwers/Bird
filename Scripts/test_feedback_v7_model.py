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
        for name in ['NatureFoods.json','WorldSpeciesCatalog.json']:
            shutil.copyfile(ROOT/'BirdingCompanion/Resources'/name,folder/name)
        model=folder/'NatureElement.swift';shutil.copyfile(ROOT/'BirdingCompanion/Models/NatureElement.swift',model)
        main=folder/'main.swift'
        main.write_text('''import Foundation
struct Species: Sendable { let id: String }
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
print("Production nature model: 24 groups decoded, 19737 reverse memberships and seen-record roundtrip passed")
''')
        binary=folder/'verify'
        subprocess.run([compiler,str(model),str(main),'-o',str(binary)],check=True)
        subprocess.run([str(binary)],check=True)

if __name__=='__main__':run()
