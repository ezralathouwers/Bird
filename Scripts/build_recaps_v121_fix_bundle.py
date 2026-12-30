"""Build a one-file, hash-bound repair for installed Overviews v12."""
from pathlib import Path
import hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[1]
PREFIX='Birder-Overzichten-v12.1-herstel/'
TARGET=ROOT/'Scripts/Birder-Overzichten-v12.1-herstel-20261230.zip'
def build():
    fixture=json.loads((ROOT/'Docs/RecapsV121BaseFixture20261230.json').read_text())
    rel='BirdingCompanion/Features/Recaps/RecapModels.swift'
    old=fixture['files'][rel].encode();blob=(ROOT/rel).read_bytes()
    plan={'version':'12.1','baseVersion':'overzichten-v12','files':{rel:{'sha256':hashlib.sha256(blob).hexdigest(),'knownOld':[hashlib.sha256(old).hexdigest()],'requiredExisting':True}}}
    (ROOT/'Docs/RecapsV121FixFiles20261230.json').write_text(json.dumps(plan,indent=2)+'\n')
    extras=['Docs/RecapsV121FixFiles20261230.json','Docs/RECAPS_V121_BUILD_FIX_20261230.md','Scripts/install_recaps_v121_fix.py','Scripts/Installeer-Overzichten-v12.1.command']
    with zipfile.ZipFile(TARGET,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
        for path in [rel]+extras+['LEESMIJ.txt']:
            info=zipfile.ZipInfo(PREFIX+path,(2026,12,30,0,0,0));info.create_system=3
            info.external_attr=(0o100755 if path.endswith('.command') else 0o100644)<<16
            actual='Docs/RECAPS_V121_BUILD_FIX_20261230.md' if path=='LEESMIJ.txt' else path
            archive.writestr(info,(ROOT/actual).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(TARGET) as archive:assert archive.testzip() is None
    digest=hashlib.sha256(TARGET.read_bytes()).hexdigest()
    Path(str(TARGET)+'.sha256').write_text(digest+'  '+str(TARGET.relative_to(ROOT))+'\n')
    result={'file':str(TARGET.relative_to(ROOT)),'bytes':TARGET.stat().st_size,'sha256':digest,'payloadFiles':1}
    (ROOT/'Docs/RecapsV121FixPackage20261230.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':build()
