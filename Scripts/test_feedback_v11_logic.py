"""Compile the actual logbook projection and wingspan value with small I/O boundaries."""
from pathlib import Path
import shutil,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[1]
def extract(source,marker):
 start=source.index(marker);i=source.index('{',start);depth=1;end=i+1
 while depth:
  depth+=(source[end]=='{')-(source[end]=='}');end+=1
 return source[start:end]
def run():
 compiler=shutil.which('swiftc')
 if not compiler:raise SystemExit('swiftc required; use verification CI or a Mac')
 wingspan=extract((ROOT/'BirdingCompanion/Models/SpeciesDetails.swift').read_text(),'struct SpeciesWingspan:')
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);shutil.copyfile(ROOT/'BirdingCompanion/Features/Logbook/LogbookModels.swift',p/'LogbookModels.swift')
  source=r'''import Foundation
struct Species: Sendable {
 let id: String;let taxonomyVersion: String;let dutchName: String;let englishName: String;let scientificName: String
 var family: BirdFamily? = nil
}
struct Observation: Sendable {let speciesID:String;let taxonomyVersion:String;let observedAt:Date}
enum BirdNETSpeciesLookup {static func species(id:String)->Species? {nil}}
struct Detail {let wingspan:SpeciesWingspan?}
enum SpeciesDetailsCatalog {static func details(for id:String)->Detail? {nil}}
func bird(_ id:String,_ name:String)->Species {Species(id:id,taxonomyVersion:"test",dutchName:name,englishName:name,scientificName:name)}
func log(_ id:String,_ time:Double=1)->Observation {Observation(speciesID:id,taxonomyVersion:"test",observedAt:Date(timeIntervalSince1970:time))}
func span(_ lo:Double,_ hi:Double)->SpeciesWingspan {SpeciesWingspan(minimumCM:lo,maximumCM:hi,method:"reported",sourceScientificName:"Test bird",sourceURL:URL(string:"https://example.org/span")!)}
let birds=[bird("a","Alpha"),bird("b","Beta"),bird("c","Gamma"),bird("d","Delta"),bird("missing","Ontbreekt"),bird("invalid","Ongeldig")]
let values=["a":span(10,100),"b":span(50,50),"c":span(30,40),"d":span(34,36),"invalid":span(-1,20)]
let logs=[log("a",9),log("b"),log("c"),log("d"),log("missing"),log("invalid"),log("a",2)]
func ids(_ input:[Observation],_ sort:LogbookSort)->[String] {LogbookProjection.species(observations:input,catalog:birds,sort:sort,wingspan:{values[$0]}).map(\.id)}
precondition(LogbookSort.family.selectingWingspan == .wingspanAscending)
precondition(LogbookSort.lastLogged.selectingWingspan == .wingspanAscending)
precondition(LogbookSort.wingspanAscending.selectingWingspan == .wingspanDescending)
precondition(LogbookSort.wingspanDescending.selectingWingspan == .wingspanAscending)
// Equal means use the ordinary Dutch-name tie-break; unknown/invalid values stay last in both directions.
let smallToLarge=["d","c","b","a","invalid","missing"]
let largeToSmall=["a","b","d","c","invalid","missing"]
precondition(ids(logs,.wingspanAscending)==smallToLarge)
precondition(ids(Array(logs.reversed()),.wingspanAscending)==smallToLarge)
precondition(ids(logs,.wingspanDescending)==largeToSmall)
precondition(ids(Array(logs.reversed()),.wingspanDescending)==largeToSmall)
precondition(LogbookProjection.species(observations:logs,catalog:birds,sort:.wingspanAscending,wingspan:{values[$0]}).first{ $0.id=="a" }!.firstObservedAt==Date(timeIntervalSince1970:2))
precondition(LogbookProjection.species(observations:[],catalog:birds,sort:.wingspanAscending,wingspan:{values[$0]}).isEmpty)
let allMissing=LogbookProjection.species(observations:[log("a"),log("b")],catalog:birds,sort:.wingspanDescending,wingspan:{_ in nil})
precondition(allMissing.map(\.id)==["a","b"])
let historical=LogbookProjection.species(observations:logs,catalog:birds,sort:.lastLogged,wingspan:{_ in fatalError("unrelated sorting must not load span data")})
precondition(historical.first?.id=="a")
print("Production logbook: wingspan mean, both directions, repeated taps, ties, missing/invalid values, duplicate logs and original discovery order passed")
'''
  (p/'main.swift').write_text(source+'\n'+wingspan+'\n')
  subprocess.run([compiler,str(p/'LogbookModels.swift'),str(p/'main.swift'),'-o',str(p/'verify')],check=True)
  subprocess.run([str(p/'verify')],check=True)
if __name__=='__main__':run()
