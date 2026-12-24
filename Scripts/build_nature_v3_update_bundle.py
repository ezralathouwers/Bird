"""Package the nature layout refinement, usable over v2, v1 or the pre-nature app."""
from pathlib import Path
import hashlib,json,subprocess,zipfile
from build_nature_update_bundle import MODIFIED as FIRST_MODIFIED
ROOT=Path(__file__).resolve().parents[1]
BASE='65b5261'
V1='b9a047d'
OLDER='1ead3de'
SOURCES=FIRST_MODIFIED+[
 'BirdingCompanion/Models/NatureElement.swift','BirdingCompanion/Features/Nature/NatureViews.swift',
 'BirdingCompanion/Resources/NatureElements.json','BirdingCompanion/Resources/NatureArtworkProvenance.json',
 'BirdingCompanion/Features/SpeciesGuide/SpeciesComponents.swift']
TARGET='Birder-Natuurverbanden-v3-update-20261224.zip'
def build():
 files=SOURCES+[str(p.relative_to(ROOT)) for p in sorted((ROOT/'BirdingCompanion/Resources/Assets.xcassets').glob('nature-*.imageset/*'))]
 records={}
 for rel in files:
  old=[]
  for commit in [BASE,V1,OLDER]:
   result=subprocess.run(['git','show',commit+':'+rel],cwd=ROOT,capture_output=True)
   if result.returncode==0:old.append(hashlib.sha256(result.stdout).hexdigest())
  records[rel]=dict(sha256=hashlib.sha256((ROOT/rel).read_bytes()).hexdigest(),knownOld=sorted(set(old)),requiredExisting=rel in FIRST_MODIFIED or rel.endswith('/SpeciesComponents.swift'))
 config=ROOT/'Docs/NatureV3UpdateFiles20261224.json'
 config.write_text(json.dumps(dict(baseCommit=BASE,files=records),indent=2)+'\n')
 scripts=['install_nature_v3_update.py','nature_update_project.py','field_update_project.py','Installeer-Natuurverbanden-v3.command']
 target=ROOT/'Scripts'/TARGET
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
  prefix='Birder-Natuurverbanden-v3-update/'
  for rel in files+['Docs/'+config.name]+['Scripts/'+x for x in scripts]:z.write(ROOT/rel,prefix+rel)
  z.writestr(prefix+'LEESMIJ.txt',(ROOT/'Docs/NATURE_RELATIONS_V3_20261224.md').read_text())
 with zipfile.ZipFile(target) as z:assert z.testzip() is None
 print(target.name,len(files),'payload files',target.stat().st_size,'bytes')
if __name__=='__main__':build()
