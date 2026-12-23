"""Build the frozen nature-guide updater without replacing local project settings."""
from pathlib import Path
import hashlib,json,subprocess,zipfile
ROOT=Path(__file__).resolve().parents[1]
BASE='1ead3de4de108692f1c79772f387fe2d09237982'
MODIFIED=[
 'BirdingCompanion/Models/Observation.swift','BirdingCompanion/Persistence/ObservationStore.swift',
 'BirdingCompanion/Features/Backups/BackupService.swift','BirdingCompanion/Features/Backups/DataBackupsView.swift',
 'BirdingCompanion/Features/Discover/DiscoverView.swift','BirdingCompanion/Features/SpeciesGuide/SpeciesDetailView.swift']
NEW=['BirdingCompanion/Models/NatureElement.swift','BirdingCompanion/Features/Nature/NatureViews.swift',
 'BirdingCompanion/Resources/NatureElements.json','BirdingCompanion/Resources/NatureArtworkProvenance.json']
def build():
 files=MODIFIED+NEW+[str(p.relative_to(ROOT)) for p in sorted((ROOT/'BirdingCompanion/Resources/Assets.xcassets').glob('nature-*.imageset/*'))]
 records={}
 for rel in files:
  old=subprocess.check_output(['git','show',BASE+':'+rel],cwd=ROOT) if rel in MODIFIED else None
  records[rel]=dict(sha256=hashlib.sha256((ROOT/rel).read_bytes()).hexdigest(),knownOld=[hashlib.sha256(old).hexdigest()] if old else [],requiredExisting=old is not None)
 config=ROOT/'Docs/NatureUpdateFiles20261223.json';config.write_text(json.dumps(dict(baseCommit=BASE,files=records),indent=2)+'\n')
 scripts=['install_nature_update.py','nature_update_project.py','field_update_project.py','Installeer-Natuurverbanden.command']
 target=ROOT/'Scripts/Birder-Natuurverbanden-update-20261223.zip'
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
  prefix='Birder-Natuurverbanden-update/'
  for rel in files+['Docs/'+config.name]+['Scripts/'+x for x in scripts]:z.write(ROOT/rel,prefix+rel)
  z.writestr(prefix+'LEESMIJ.txt',(ROOT/'Docs/NATURE_RELATIONS_20261223.md').read_text())
 with zipfile.ZipFile(target) as z:assert z.testzip() is None
 print(target.name,len(files),'payload files',target.stat().st_size,'bytes')
if __name__=='__main__':build()
