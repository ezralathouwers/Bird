"""Build the small, offline, hash-bound recap update. No art or private data included."""
from pathlib import Path
import hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'Docs/RecapsV12UpdateFiles20261230.json'
TARGET=ROOT/'Scripts/Birder-Overzichten-v12-update-20261230.zip'
PREFIX='Birder-Overzichten-v12-update/'

def build():
    fixture=json.loads((ROOT/'Docs/RecapsBaseFixture20261230.json').read_text())
    paths=['BirdingCompanion/App/CompanionRootView.swift','BirdingCompanion/Features/Discover/DiscoverView.swift',
           'BirdingCompanion/Features/Recaps/RecapModels.swift','BirdingCompanion/Features/Recaps/RecapViews.swift']
    plan={'version':12,'baseVersion':'feedback-v11','files':{}}
    for rel in paths:
        old=fixture['files'].get(rel)
        plan['files'][rel]={'sha256':hashlib.sha256((ROOT/rel).read_bytes()).hexdigest(),
                            'knownOld':[hashlib.sha256(old.encode()).hexdigest()] if old is not None else [],
                            'requiredExisting':old is not None}
    PLAN.write_text(json.dumps(plan,indent=2)+'\n')
    extras=['Docs/RecapsV12UpdateFiles20261230.json','Docs/RECAPS_20261230.md',
            'Scripts/install_recaps_v12_update.py','Scripts/recaps_update_project.py',
            'Scripts/field_update_project.py','Scripts/Installeer-Overzichten-v12.command']
    with zipfile.ZipFile(TARGET,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
        for rel in paths+extras+['LEESMIJ.txt']:
            info=zipfile.ZipInfo(PREFIX+rel,(2026,12,30,0,0,0));info.create_system=3
            info.external_attr=(0o100755 if rel.endswith('.command') else 0o100644)<<16
            blob=(ROOT/('Docs/RECAPS_20261230.md' if rel=='LEESMIJ.txt' else rel)).read_bytes()
            archive.writestr(info,blob,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(TARGET) as archive:assert archive.testzip() is None
    digest=hashlib.sha256(TARGET.read_bytes()).hexdigest()
    Path(str(TARGET)+'.sha256').write_text(digest+'  '+str(TARGET.relative_to(ROOT))+'\n')
    metadata={'file':str(TARGET.relative_to(ROOT)),'bytes':TARGET.stat().st_size,'sha256':digest,'payloadFiles':len(paths)}
    (ROOT/'Docs/RecapsV12Package20261230.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print(json.dumps(metadata,indent=2))
if __name__=='__main__':build()
