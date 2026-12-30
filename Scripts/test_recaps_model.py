"""Compile the real recap projection and real record/goal models; stub only unrelated archive types."""
from pathlib import Path
import shutil,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[1]

def run():
    compiler=shutil.which('swiftc')
    if not compiler:raise SystemExit('swiftc required: run read-only verification CI or use a Mac')
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        for rel in ['Models/Observation.swift','Features/Goals/GoalModels.swift','Features/Recaps/RecapModels.swift']:
            shutil.copyfile(ROOT/'BirdingCompanion'/rel,folder/Path(rel).name)
        (folder/'main.swift').write_text(r'''import Foundation
struct NatureSeenRecord: Codable, Equatable, Sendable, Identifiable { let id:String; let seenAt:Date }
var checks = 0
@MainActor func expect(_ condition: @autoclosure () -> Bool, _ label:String) {
    checks += 1
    guard condition() else { fatalError(label) }
}
var cal = Calendar(identifier:.gregorian)
cal.timeZone=TimeZone(identifier:"Europe/Brussels")!
@MainActor func date(_ y:Int,_ m:Int,_ d:Int,_ hour:Int=12,_ minute:Int=0)->Date {
    cal.date(from:DateComponents(year:y,month:m,day:d,hour:hour,minute:minute))!
}
@MainActor func log(_ species:String,_ when:Date,_ confirmed:Bool=true,_ captive:Bool=false,_ session:UUID?=nil,_ place:String="Polder",_ country:String?="BE")->Observation {
    Observation(speciesID:species,taxonomyVersion:"test",observedAt:when,locationName:place,count:3,notes:"",status:confirmed ? .confirmed : .uncertain,isCaptive:captive,countryCode:country,sessionID:session)
}
@MainActor func session(_ start:Date,_ end:Date?,_ live:Bool=false)->BirdSession {
    BirdSession(locationName:"Sessieplek",latitude:51,longitude:4,countryCode:"NL",startedAt:start,endedAt:end,isLive:live)
}
let december=RecapPeriod(year:2026,month:12)
let annual=RecapPeriod(year:2026)
let end=date(2027,1,1,0)
let afterClosing=date(2027,1,1,2)
expect(december.interval(calendar:cal)!.end == end,"December end")
expect(annual.interval(calendar:cal)!.end == end,"Year end")
expect(december.previous(calendar:cal)==RecapPeriod(year:2026,month:11),"Prior month")
expect(RecapPeriod(year:2027,month:1).previous(calendar:cal)==december,"Year rollover")
expect(RecapPeriod(year:2026,month:13).interval(calendar:cal)==nil,"Invalid month")
expect(RecapPeriod(year:0).interval(calendar:cal)==nil,"Invalid year")
let leap=RecapPeriod(year:2024,month:2).interval(calendar:cal)!
expect(cal.dateComponents([.day],from:leap.start,to:leap.end).day==29,"Leap February")
let springDuration: TimeInterval = 31.0 * 86400.0 - 3600.0
expect(RecapPeriod(year:2026,month:3).interval(calendar:cal)!.duration == springDuration,"DST boundaries")
let autumnDuration: TimeInterval = 31.0 * 86400.0 + 3600.0
expect(RecapPeriod(year:2026,month:10).interval(calendar:cal)!.duration == autumnDuration,"Autumn DST")
let before=log("return",date(2025,2,1))
let cross=session(date(2026,11,30,23),date(2026,12,1,1))
let overlap=session(date(2026,12,1,0,30),date(2026,12,1,2))
let crossYear=session(date(2026,12,31,23),date(2027,1,1,1))
let live=session(date(2026,12,12,9),nil,true)
let logs=[before,log("old",date(2026,11,1)),log("old",date(2026,12,1,0)),
          log("new",date(2026,12,2),true,false,cross.id,"51.123, 4.123"),
          log("new",date(2026,12,3)),log("return",date(2026,12,4)),
          log("uncertain",date(2026,12,5),false),log("captive",date(2026,12,5),true,true),
          log("at-end",end),log("future",date(2027,2,1))]
let plant=NatureSeenRecord(id:"nature:oak",seenAt:date(2026,12,5))
let goal=BirdGoal(name:"Mijn vogels",speciesIDs:["old","new","return"],createdAt:date(2026,1,1))
@MainActor func report(_ p:RecapPeriod=december,_ input:[Observation]=logs,_ now:Date=afterClosing)->BirdingRecap {
    RecapProjection.report(p,observations:input,sessions:[cross,overlap,crossYear,live],plants:[plant],goals:[goal],now:now,calendar:cal)
}
let r=report()
expect(r.observations.count==4,"Confirmed wild logs, half-open end; individuals are not log count")
expect(r.species.count==3,"Deduplicate species")
expect(r.newSpecies==["new"],"Lifers use full prior history, not previous month only")
expect(r.returning?.speciesID=="return" && r.returning!.days>600,"Long-gap rediscovery")
expect(r.sessions.count==4,"Cross-boundary and live sessions")
expect(r.duration==10800,"Clipped and merged completed session duration; no live duration")
expect(report(december,logs,end).duration==7200,"At midnight the cross-year session is not finished yet")
expect(r.activeDays==4,"Active days")
expect(r.plants.count==1,"Marked-seen plants")
expect(r.goals.first?.gained==1 && r.goals.first?.completed==true,"Current goal applied to historical logbook")
expect(r.places.contains { $0.name=="Sessieplek" && $0.countryCode=="NL" },"Session title and country replace coordinates")
expect(r.countries.contains { $0.id=="NL" },"Country projection")
expect(r.previousSpecies==1 && r.previousObservations==1,"Full previous period comparison")
expect(r.bins.count==31 && r.bins.last!.cumulativeSpecies==3,"Daily bins and cumulative dedup")
expect(!r.ongoing,"Period closes at boundary")
expect(report(december,logs+[logs[2]]).observations.count==4,"Defensive record ID dedup")
let reversed=report(december,Array(logs.reversed()))
expect(reversed.species.map(\.id)==r.species.map(\.id),"Stable species ordering for reversed input")
expect(reversed.places.map(\.id)==r.places.map(\.id),"Stable place grouping for reversed input")
expect(reversed.countries.map(\.species)==r.countries.map(\.species),"Stable country counts for reversed input")
expect(reversed.sessions.map(\.id)==r.sessions.map(\.id),"Stable session ranking for reversed input")

let ongoing=report(december,logs,date(2026,12,2,13))
expect(ongoing.ongoing && ongoing.observations.count==2,"Cut off future records in current period")
expect(ongoing.previousSpecies==nil,"No misleading whole-period comparison")
expect(ongoing.bins.count==2,"No future chart buckets")
let year=report(annual)
expect(year.bins.count==12 && year.species.count==3,"12-month year")
expect(year.newSpecies==["old","new"],"Annual lifers differ from December lifers")
expect(year.bins.last!.cumulativeSpecies==3,"Annual cumulative unique species")
expect(year.previousSpecies==1,"Compare actual previous year")
let empty=report(december,[])
expect(empty.species.isEmpty && empty.newSpecies.isEmpty,"No fabricated birds")
let cleanEmpty=RecapProjection.report(december,observations:[],sessions:[],plants:[],goals:[],now:end,calendar:cal)
expect(!cleanEmpty.hasActivity && cleanEmpty.duration==0,"Honest empty report")
let futurePeriod=report(RecapPeriod(year:2027,month:12),logs,date(2026,12,30))
expect(!futurePeriod.hasActivity && futurePeriod.duration==0,"Future period does not inherit current live session")
let unfinished=RecapProjection.report(december,observations:[],sessions:[session(date(2026,12,29),date(2027,1,1))],plants:[],goals:[],now:date(2026,12,30),calendar:cal)
expect(unfinished.duration==0,"Future end is not a completed session")

let oldRecords=RecapProjection.report(december,observations:[log("a",date(2026,12,3),true,false,nil,"51.123, 4.567",nil)],sessions:[],plants:[],goals:[],now:end,calendar:cal)
expect(oldRecords.places.first!.name=="Naamloze plek","No coordinate titles")
expect(RecapProjection.looksLikeCoordinates("-12.345, 45.678"),"Signed coordinates")
expect(!RecapProjection.looksLikeCoordinates("Polder van Bazel"),"Retain place names")
let archive=RecapProjection.archive(observations:[],sessions:[],plants:[],now:date(2026,12,30),calendar:cal)
expect(archive.contains(december) && archive.contains(annual),"Explicit December and year previews")
let extended=RecapProjection.archive(observations:[before],sessions:[],plants:[],now:end,calendar:cal)
expect(extended.contains(RecapPeriod(year:2025,month:2)),"Historical archive")
expect(extended.first==annual,"Newest year first")
let remembered=RecapProjection.archive(observations:[],sessions:[],plants:[],now:date(2027,4,1),calendar:cal,remembered:["month-2027-01","month-2027-99","year-junk","month-2030-01"])
expect(remembered.contains(RecapPeriod(year:2027,month:1)),"A delivered recap remains archived after log deletions")
expect(!remembered.contains(RecapPeriod(year:2030,month:1)),"Invalid/future preference keys do not create archive entries")
expect(RecapPeriod(deliveryID:december.id)==december && RecapPeriod(deliveryID:annual.id)==annual,"Stable period key round trip")

let jan=date(2027,1,4)
let due=RecapDelivery.candidate(now:jan,delivered:[],observations:logs,sessions:[],plants:[],calendar:cal)
expect(due==annual,"January yearly priority, no two popups")
let receipts=RecapDelivery.receipts(for:annual)
expect(receipts.contains(annual.id) && receipts.contains(december.id),"Year receipt also covers December delivery")
expect(RecapDelivery.candidate(now:jan,delivered:receipts,observations:logs,sessions:[],plants:[],calendar:cal)==nil,"Once-only receipt")
expect(RecapDelivery.candidate(now:date(2027,2,5),delivered:[],observations:[log("a",date(2027,1,1))],sessions:[],plants:[],calendar:cal)==RecapPeriod(year:2027,month:1),"First later opening")
expect(RecapDelivery.candidate(now:date(2027,2,5),delivered:[],observations:[],sessions:[],plants:[],calendar:cal)==nil,"No blank automatic popup")
expect(RecapDelivery.candidate(now:jan,delivered:[],observations:[log("uncertain",date(2026,12,3),false)],sessions:[],plants:[],calendar:cal)==nil,"No suggestion-only report delivery")
expect(RecapProjection.mergedDuration([DateInterval(start:date(2026,1,1,1),end:date(2026,1,1,4)),DateInterval(start:date(2026,1,1,2),end:date(2026,1,1,3))])==10800,"Nested overlap")
expect(RecapProjection.mergedDuration([])==0,"Empty time intervals")
// Import, edit or restore of the same observations does not change delivery identity.
expect(RecapDelivery.candidate(now:jan,delivered:receipts,observations:Array(logs.reversed()),sessions:[],plants:[],calendar:cal)==nil,"No import/restore replay")
print("Production recap projection: \(checks) assertions passed (periods, DST/leap, future cutoff, lifers, returns, sessions, time union, places, goals, yearly bins, archive and delivery)")
''')
        subprocess.run([compiler,'-swift-version','6','-Xfrontend','-warn-long-expression-type-checking=200','-module-cache-path',str(folder/'ModuleCache'),*[str(folder/p) for p in ['Observation.swift','GoalModels.swift','RecapModels.swift','main.swift']],'-o',str(folder/'verify')],check=True,timeout=120)
        subprocess.run([str(folder/'verify')],check=True,timeout=120)
if __name__=='__main__':run()
