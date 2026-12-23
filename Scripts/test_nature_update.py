import hashlib,json,subprocess,tempfile,unittest,zipfile
from pathlib import Path
import install_nature_update as updater
from nature_update_project import update_project
from build_nature_update_bundle import MODIFIED,BASE

ROOT=Path(__file__).resolve().parents[1]
class NatureUpdateTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.project=Path(self.tmp.name)
  for rel in MODIFIED+['BirdingCompanion.xcodeproj/project.pbxproj']:
   p=self.project/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(subprocess.check_output(['git','show',BASE+':'+rel],cwd=ROOT))
  self.pbx=self.project/'BirdingCompanion.xcodeproj/project.pbxproj'
  self.pbx.write_text(self.pbx.read_text().replace('org.example.BirdingCompanion','be.owner.MyBirder').replace('CODE_SIGN_STYLE = Automatic;','CODE_SIGN_STYLE = Automatic; DEVELOPMENT_TEAM = OWNTEAM;'))
  self.private=self.project/'BirdingCompanion/Resources/PrivateBirdLifeRanges/private.bin';self.private.parent.mkdir(parents=True);self.private.write_bytes(b'owner maps')
  self.art=self.project/'BirdingCompanion/Resources/Assets.xcassets/birdnet-v3-BN00001-primary.imageset/local.png';self.art.parent.mkdir(parents=True);self.art.write_bytes(b'owner artwork')
 def test_apply_rerun_and_owner_settings(self):
  before=self.pbx.read_text()
  self.assertEqual(updater.apply(self.project),31)
  self.assertEqual(updater.apply(self.project),0)
  after=self.pbx.read_text()
  self.assertEqual(after.count('DEVELOPMENT_TEAM = OWNTEAM;'),before.count('DEVELOPMENT_TEAM = OWNTEAM;'))
  self.assertEqual(after.count('be.owner.MyBirder'),before.count('be.owner.MyBirder'))
  self.assertEqual(self.private.read_bytes(),b'owner maps');self.assertEqual(self.art.read_bytes(),b'owner artwork')
 def test_unknown_local_source_stops_before_replacing_any_file(self):
  path=self.project/MODIFIED[-1];path.write_text('// owner changed this')
  before=self.pbx.read_bytes()
  with self.assertRaisesRegex(ValueError,'Onbekende'):updater.apply(self.project)
  self.assertEqual(self.pbx.read_bytes(),before)
  self.assertFalse((self.project/'BirdingCompanion/Models/NatureElement.swift').exists())
  self.assertEqual(path.read_text(),'// owner changed this')
 def test_interruption_restores_every_original(self):
  before={p:p.read_bytes() for p in self.project.rglob('*') if p.is_file()}
  def interrupt():raise RuntimeError('interrupted')
  with self.assertRaisesRegex(RuntimeError,'interrupted'):updater.apply(self.project,after_write=interrupt)
  for p,blob in before.items():self.assertEqual(p.read_bytes(),blob)
  self.assertFalse((self.project/'BirdingCompanion/Models/NatureElement.swift').exists())
  self.assertFalse((self.project/'.artwork-api/pending-nature-update.json').exists())
 def test_project_transform_idempotent_and_resources_registered(self):
  before=self.pbx.read_text();after=update_project(before)
  self.assertEqual(update_project(after),after)
  for x in ['NatureElement.swift','NatureViews.swift','NatureElements.json','NatureArtworkProvenance.json']:self.assertEqual(after.count(x),1)
 def test_sources_and_asset_hashes_match_catalog(self):
  from PIL import Image
  plants=json.loads((ROOT/'BirdingCompanion/Resources/NatureElements.json').read_text())
  birds={b['id'] for b in json.loads((ROOT/'BirdingCompanion/Resources/WorldSpeciesCatalog.json').read_text())}
  self.assertEqual(len(plants),10);self.assertEqual(len({p['id'] for p in plants}),10)
  for p in plants:
   self.assertTrue(p['sources']);self.assertTrue(all(s['url'].startswith('https://') for s in p['sources']))
   for season in p['seasons']:self.assertTrue(all(1<=n<=12 for n in season['months']))
   for relation in p['relations']:
    self.assertIn(relation['speciesID'],birds)
    self.assertTrue(all(1<=n<=12 for n in relation['months']))
  records=json.loads((ROOT/'BirdingCompanion/Resources/NatureArtworkProvenance.json').read_text())
  self.assertEqual({r['id'] for r in records},{p['id'] for p in plants})
  for r in records:
   f=ROOT/r['file'];self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(),r['sha256'])
   with Image.open(f) as im:self.assertEqual(im.mode,'RGBA');self.assertEqual(im.getchannel('A').getextrema()[0],0)
 def test_shipped_payload_and_launcher(self):
  with zipfile.ZipFile(ROOT/'Scripts/Birder-Natuurverbanden-update-20261223.zip') as z:
   self.assertIsNone(z.testzip())
   for path,record in json.loads((ROOT/'Docs/NatureUpdateFiles20261223.json').read_text())['files'].items():
    self.assertEqual(hashlib.sha256(z.read('Birder-Natuurverbanden-update/'+path)).hexdigest(),record['sha256'])
   launch=z.getinfo('Birder-Natuurverbanden-update/Scripts/Installeer-Natuurverbanden.command')
   self.assertTrue(launch.external_attr>>16&0o111)
if __name__=='__main__':unittest.main()
