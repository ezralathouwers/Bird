"""Package exact v11 payload as a small installer and two hash-bound artwork ZIPs."""
from pathlib import Path
import hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[1]
PREFIX='Birder-Feedback-v11-update/'
DATE=(2026,12,30,0,0,0)
PLAN=ROOT/'Docs/FeedbackV11UpdateFiles20261230.json'
TARGET=ROOT/'Scripts/Birder-Feedback-v11-update-20261230.zip'
def sha(blob):return hashlib.sha256(blob).hexdigest()
def info(name,executable=False):
 i=zipfile.ZipInfo(PREFIX+name,DATE);i.create_system=3;i.external_attr=(0o100755 if executable else 0o100644)<<16;return i
def build():
 plan=json.loads(PLAN.read_text());pngs=[p for p in plan['files'] if p.endswith('.png')]
 groups=[[],[]];sizes=[0,0]
 for rel in sorted(pngs,key=lambda p:(-(ROOT/p).stat().st_size,p)):
  i=sizes.index(min(sizes));groups[i].append(rel);sizes[i]+=(ROOT/rel).stat().st_size
 plan['archives']={};bundles=[]
 for i,rels in enumerate(groups):
  name=f'Birder-Feedback-v11-illustraties-{chr(65+i)}-20261230.zip';path=ROOT/'Scripts'/name
  with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
   for rel in sorted(rels):
    blob=(ROOT/rel).read_bytes();assert sha(blob)==plan['files'][rel]['sha256'];z.writestr(info(rel),blob);plan['files'][rel]['archive']=name
  assert path.stat().st_size<95*1024*1024,'Archive too large for repository delivery'
  row=dict(file=str(path.relative_to(ROOT)),bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
  plan['archives'][name]=row;bundles.append(row)
 PLAN.write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
 extras=['Docs/FeedbackV11UpdateFiles20261230.json','Docs/FEEDBACK_V11_20261230.md','Docs/FeedbackV11Preview.html','Docs/FEEDBACK_V11_ARTWORK.json','Docs/NatureArtworkQualityV11_20261230.json','Docs/NaturePlantExpansionV11_20261230.json','Docs/NatureFoodCoverage20261229.json','Docs/Data/EltonTraits/README.md','Scripts/install_feedback_v11_update.py','Scripts/nature_v4_update_project.py','Scripts/nature_update_project.py','Scripts/field_update_project.py','Scripts/Installeer-Feedback-v11.command']
 with zipfile.ZipFile(TARGET,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for rel in [p for p in plan['files'] if p not in pngs]+extras:
   blob=(ROOT/rel).read_bytes()
   if rel in plan['files']:assert sha(blob)==plan['files'][rel]['sha256']
   z.writestr(info(rel,rel.endswith('.command')),blob)
  z.writestr(info('LEESMIJ.txt'),(ROOT/'Docs/FEEDBACK_V11_20261230.md').read_bytes())
 bundles.insert(0,dict(file=str(TARGET.relative_to(ROOT)),bytes=TARGET.stat().st_size,sha256=sha(TARGET.read_bytes())))
 for row in bundles:
  path=ROOT/row['file'];Path(str(path)+'.sha256').write_text(row['sha256']+'  '+row['file']+'\n')
  with zipfile.ZipFile(path) as z:assert z.testzip() is None
 metadata=dict(payloadFiles=len(plan['files']),bundles=bundles)
 (ROOT/'Docs/FeedbackV11Package20261230.json').write_text(json.dumps(metadata,indent=2)+'\n');print(json.dumps(metadata,indent=2))
if __name__=='__main__':build()
