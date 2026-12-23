"""Package the nature detail redesign, usable over v1 or the pre-nature app."""
from pathlib import Path
import hashlib,json,subprocess,zipfile
from build_nature_update_bundle import MODIFIED as FIRST_MODIFIED
ROOT=Path(__file__).resolve().parents[1]
BASE='b9a047d'
OLDER='1ead3de'
SOURCES=FIRST_MODIFIED+[
 'BirdingCompanion/Models/NatureElement.swift','BirdingCompanion/Features/Nature/NatureViews.swift',
 'BirdingCompanion/Resources/NatureElements.json','BirdingCompanion/Resources/NatureArtworkProvenance.json',
 'BirdingCompanion/Features/SpeciesGuide/SpeciesComponents.swift']
TARGET='Birder-Natuurverbanden-v2-update-20261223.zip'
def build():
 files=SOURCES+[str(p.relative_to(ROOT)) for p in sorted((ROOT/'BirdingCompanion/Resources/Assets.xcassets').glob('nature-*.imageset/*'))]
 records={}
 for rel in files:
  old=[]
  for commit in [BASE,OLDER]:
   result=subprocess.run(['git','show',commit+':'+rel],cwd=ROOT,capture_output=True)
   if result.returncode==0:old.append(hashlib.sha256(result.stdout).hexdigest())
  records[rel]=dict(sha256=hashlib.sha256((ROOT/rel).read_bytes()).hexdigest(),knownOld=sorted(set(old)),requiredExisting=rel in FIRST_MODIFIED or rel.endswith('/SpeciesComponents.swift'))
 config=ROOT/'Docs/NatureV2UpdateFiles20261223.json'
 config.write_text(json.dumps(dict(baseCommit=BASE,files=records),indent=2)+'\n')
 scripts=['install_nature_v2_update.py','nature_update_project.py','field_update_project.py','Installeer-Natuurverbanden-v2.command']
 target=ROOT/'Scripts'/TARGET
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
  prefix='Birder-Natuurverbanden-v2-update/'
  for rel in files+['Docs/'+config.name]+['Scripts/'+x for x in scripts]:z.write(ROOT/rel,prefix+rel)
  z.writestr(prefix+'LEESMIJ.txt',(ROOT/'Docs/NATURE_RELATIONS_V2_20261223.md').read_text())
 with zipfile.ZipFile(target) as z:assert z.testzip() is None
 print(target.name,len(files),'payload files',target.stat().st_size,'bytes')
if __name__=='__main__':build()
