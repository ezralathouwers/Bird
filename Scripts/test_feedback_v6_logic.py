"""Run exact pure Swift helpers extracted from the modified production sources."""
from pathlib import Path
import shutil, subprocess, tempfile

ROOT = Path(__file__).resolve().parents[1]

def declaration(path, marker):
    text = (ROOT / path).read_text()
    start = text.index(marker)
    opening = text.index('{', start)
    depth = 1
    end = opening + 1
    while depth:
        if text[end] == '{': depth += 1
        elif text[end] == '}': depth -= 1
        end += 1
    return text[start:end]

def run():
    compiler = shutil.which('swiftc')
    if not compiler:
        raise SystemExit('swiftc is required; run on the read-only verification CI or a Mac.')
    nature = 'BirdingCompanion/Features/Nature/NatureViews.swift'
    helpers = '\n'.join([
        declaration(nature, 'enum NatureSeasonSky'),
        declaration(nature, 'enum NatureBirdLinks'),
        declaration('BirdingCompanion/Features/Sessions/SessionEnhancements.swift', 'enum SessionSpeciesPartition')
    ])
    source = '''import Foundation
struct Species { let id: String }
struct SpeciesHabitatAssignment {
    let speciesID: String
    let primarySceneID: String
    let secondarySceneIDs: [String]
    let reviewStatus: String
}
enum HabitatSceneCatalog { static let assignments: [SpeciesHabitatAssignment] = [] }
''' + helpers + '''
func check(_ value: Bool, _ label: String) { precondition(value, label) }
check(NatureSeasonSky.index(months: [3,4,5]) == 0, "spring")
check(NatureSeasonSky.index(months: [6,7,8]) == 1, "summer")
check(NatureSeasonSky.index(months: [9,10,11]) == 2, "autumn")
check(NatureSeasonSky.index(months: [12,1,2]) == 3, "winter")
check(NatureSeasonSky.index(months: [3,4,5,6,7,8]) == 0, "spring summer period")
check(NatureSeasonSky.index(months: [9,10,11,12,1,2]) == 2, "autumn winter period")
check(NatureSeasonSky.index(months: [12,1,2,3,4,5]) == 3, "winter spring period")
check(NatureSeasonSky.index(months: []) == 0, "empty season fallback")
let assignments = [
    SpeciesHabitatAssignment(speciesID: "primary", primarySceneID: "wood", secondarySceneIDs: [], reviewStatus: "source-checked"),
    SpeciesHabitatAssignment(speciesID: "secondary", primarySceneID: "wet", secondarySceneIDs: ["wood"], reviewStatus: "source-derived"),
    SpeciesHabitatAssignment(speciesID: "draft", primarySceneID: "wood", secondarySceneIDs: [], reviewStatus: "draft"),
    SpeciesHabitatAssignment(speciesID: "other", primarySceneID: "wet", secondarySceneIDs: [], reviewStatus: "source-checked")
]
check(NatureBirdLinks.habitatSpecies("wood", assignments: assignments) == Set(["primary", "secondary"]), "primary plus secondary; no drafts or unrelated birds")
check(NatureBirdLinks.habitatSpecies("unknown", assignments: assignments).isEmpty, "unknown habitat")
let birds = [Species(id: "unknown"), Species(id: "likely"), Species(id: "wanderer"), Species(id: "regular")]
let groups = SessionSpeciesPartition.groups(birds, likelyIDs: ["regular", "likely"])
check(groups.likely.map(\\.id) == ["likely", "regular"], "likely ordering")
check(groups.other.map(\\.id) == ["unknown", "wanderer"], "all uncertain birds retained")
check(groups.likely.count + groups.other.count == birds.count, "partition loses no match")
print("13 production-helper assertions passed")
'''
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / 'main.swift'
        path.write_text(source)
        executable = Path(temp) / 'verify'
        subprocess.run([compiler, str(path), '-o', str(executable)], check=True)
        subprocess.run([str(executable)], check=True)

if __name__ == '__main__': run()
