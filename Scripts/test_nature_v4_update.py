import hashlib,json,subprocess,tempfile,unittest,zipfile
from pathlib import Path
from PIL import Image
import install_nature_v4_update as updater
from build_nature_v4_update_bundle import BASE,V2,V1,OLDER,SOURCES,TARGET

ROOT=Path(__file__).resolve().parents[1]
PLAN=json.loads((ROOT/'Docs/NatureV4UpdateFiles20261224.json').read_text())
class NatureV4UpdateTests(unittest.TestCase):
 def fixture(self,commit=BASE):
  temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);root=Path(temp.name)
  for rel in list(PLAN['files'])+['BirdingCompanion.xcodeproj/project.pbxproj']:
   old=subprocess.run(['git','show',commit+':'+rel],cwd=ROOT,capture_output=True)
   if old.returncode:continue
   p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(old.stdout)
  pbx=root/'BirdingCompanion.xcodeproj/project.pbxproj'
  pbx.write_text(pbx.read_text().replace('org.example.BirdingCompanion','be.owner.Birder').replace('CODE_SIGN_STYLE = Automatic;','CODE_SIGN_STYLE = Automatic; DEVELOPMENT_TEAM = OWNTEAM;'))
  for rel,value in [('BirdingCompanion/Resources/PrivateBirdLifeRanges/private.bin',b'owner private maps'),('BirdingCompanion/Resources/Assets.xcassets/owner-bird.imageset/image.png',b'owner bird'),('observations-v1.json',b'{"natureSeen":[{"id":"nature:quercus-robur","seenAt":123}],"observations":[]}')]:
   p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(value)
  return root
 def test_upgrade_v3_preserves_statuses_signing_and_original_branches(self):
  project=self.fixture();history=(project/'observations-v1.json').read_bytes();pbx=(project/'BirdingCompanion.xcodeproj/project.pbxproj').read_bytes()
  branch=project/'BirdingCompanion/Resources/Assets.xcassets/nature-quercus-robur.imageset/illustration.png';old=branch.read_bytes()
  self.assertEqual(updater.apply(project),27)
  self.assertEqual(updater.apply(project),0)
  self.assertEqual((project/'observations-v1.json').read_bytes(),history)
  self.assertIn('OWNTEAM',(project/'BirdingCompanion.xcodeproj/project.pbxproj').read_text())
  self.assertIn('NatureFoods.json',(project/'BirdingCompanion.xcodeproj/project.pbxproj').read_text())
  self.assertEqual(branch.read_bytes(),old)
  self.assertEqual((project/'BirdingCompanion/Resources/PrivateBirdLifeRanges/private.bin').read_bytes(),b'owner private maps')
  self.assertEqual((project/'BirdingCompanion/Resources/Assets.xcassets/owner-bird.imageset/image.png').read_bytes(),b'owner bird')
 def test_cumulative_install_over_pre_nature_version(self):
  project=self.fixture(OLDER)
  self.assertEqual(updater.apply(project),94)
  self.assertEqual(updater.apply(project),0)
  self.assertIn('OWNTEAM',(project/'BirdingCompanion.xcodeproj/project.pbxproj').read_text())
 def test_cumulative_install_over_v1(self):
  project=self.fixture(V1)
  self.assertEqual(updater.apply(project),70)
  self.assertEqual(updater.apply(project),0)
 def test_pending_v2_update_requires_original_recovery(self):
  project=self.fixture();pending=project/'.artwork-api/pending-nature-v2-update.json'
  pending.parent.mkdir();pending.write_text('{}')
  before=(project/'BirdingCompanion/Features/Nature/NatureViews.swift').read_bytes()
  with self.assertRaisesRegex(ValueError,'onderbroken Natuurverbanden-v2'):updater.apply(project)
  self.assertEqual((project/'BirdingCompanion/Features/Nature/NatureViews.swift').read_bytes(),before)
 def test_cumulative_install_over_v2(self):
  project=self.fixture(V2)
  self.assertEqual(updater.apply(project),29)
  self.assertEqual(updater.apply(project),0)
 def test_unknown_local_change_stops_before_file_replacement(self):
  project=self.fixture();target=project/'BirdingCompanion/Features/Nature/NatureViews.swift';target.write_text('// owner changed this')
  with self.assertRaisesRegex(ValueError,'Onbekende'):updater.apply(project)
  self.assertEqual(target.read_text(),'// owner changed this')
  self.assertEqual((project/'BirdingCompanion/Resources/Assets.xcassets/nature-quercus-robur-leaf.imageset/illustration.png').read_bytes(),(ROOT/'BirdingCompanion/Resources/Assets.xcassets/nature-quercus-robur-leaf.imageset/illustration.png').read_bytes())
 def test_interruption_restores_original_sources_and_artwork(self):
  project=self.fixture();before={p:p.read_bytes() for p in project.rglob('*') if p.is_file()}
  def interrupt():raise RuntimeError('interrupted')
  with self.assertRaises(RuntimeError):updater.apply(project,after_write=interrupt)
  for p,blob in before.items():self.assertEqual(p.read_bytes(),blob)
  self.assertEqual((project/'BirdingCompanion/Resources/Assets.xcassets/nature-quercus-robur-leaf.imageset/illustration.png').read_bytes(),(ROOT/'BirdingCompanion/Resources/Assets.xcassets/nature-quercus-robur-leaf.imageset/illustration.png').read_bytes())
  self.assertFalse((project/'.artwork-api/pending-nature-v4-update.json').exists())
 def test_twenty_plants_ten_foods_and_sixty_complete_art_roles(self):
  plants=json.loads((ROOT/'BirdingCompanion/Resources/NatureElements.json').read_text())
  foods=json.loads((ROOT/'BirdingCompanion/Resources/NatureFoods.json').read_text())
  self.assertEqual(len(plants),20);self.assertEqual(len({p['id'] for p in plants}),20)
  self.assertEqual(len(foods),10);self.assertEqual(len({p['id'] for p in foods}),10)
  bird_ids={p['id'] for p in json.loads((ROOT/'BirdingCompanion/Resources/WorldSpeciesCatalog.json').read_text())}
  for food in foods:
   self.assertTrue(food['speciesIDs']);self.assertTrue(set(food['speciesIDs'])<=bird_ids)
  for p in plants:
   self.assertTrue({r['speciesID'] for r in p['relations']}<=bird_ids)
  original=json.loads(subprocess.check_output(['git','show',BASE+':BirdingCompanion/Resources/NatureElements.json'],cwd=ROOT))
  self.assertEqual(plants[:10],original)
  metadata=json.loads((ROOT/'BirdingCompanion/Resources/NatureArtworkProvenance.json').read_text())
  self.assertEqual(len(metadata),40);self.assertEqual(len({r['sha256'] for r in metadata}),40)
  for row in metadata:
   file=ROOT/row['file'];self.assertEqual(hashlib.sha256(file.read_bytes()).hexdigest(),row['sha256'])
   with Image.open(file) as im:
    self.assertEqual(im.mode,'RGBA');self.assertEqual(im.getchannel('A').getextrema()[0],0)
    box=im.getchannel('A').point(lambda n:255 if n>8 else 0).getbbox()
    self.assertGreater(box[0],0);self.assertGreater(box[1],0)
    self.assertLess(box[2],im.width);self.assertLess(box[3],im.height)
  for plant in plants:
   if 'artworkRegions' not in plant:
    for suffix in ['', '-leaf','-dynamic']:
     self.assertTrue((ROOT/('BirdingCompanion/Resources/Assets.xcassets/'+plant['id'].replace(':','-')+suffix+'.imageset/illustration.png')).is_file())
    continue
   atlas=next(r for r in metadata if r['id']==plant['id'])
   self.assertEqual(atlas['regions'],plant['artworkRegions'])
   with Image.open(ROOT/atlas['file']) as im:
    a=im.getchannel('A')
    for role,reg in atlas['regions'].items():
     self.assertGreater(reg['width'],0);self.assertGreater(reg['height'],0)
     self.assertGreaterEqual(reg['x'],0);self.assertLessEqual(reg['x']+reg['width'],1)
     x0=round(reg['x']*im.width);x1=min(im.width-1,round((reg['x']+reg['width'])*im.width)-1)
     # Check panel cuts do not slice opaque plant tissue. Source originals stay intact.
     self.assertFalse(any(a.getpixel((x,y))>32 for x in [x0,x1] for y in range(im.height)),(plant['id'],role))
 def test_food_resource_registration_is_idempotent(self):
  from nature_v4_update_project import update_project
  text=(ROOT/'BirdingCompanion.xcodeproj/project.pbxproj').read_text()
  self.assertEqual(update_project(text),text)
  self.assertEqual(text.count('path = "BirdingCompanion/Resources/NatureFoods.json"'),1)
 def test_download_bundle_has_exact_complete_payload_and_executable_launcher(self):
  with zipfile.ZipFile(ROOT/'Scripts'/TARGET) as z:
   self.assertIsNone(z.testzip())
   for rel,row in PLAN['files'].items():self.assertEqual(hashlib.sha256(z.read('Birder-Natuurverbanden-v4-update/'+rel)).hexdigest(),row['sha256'])
   self.assertTrue(z.getinfo('Birder-Natuurverbanden-v4-update/Scripts/Installeer-Natuurverbanden-v4.command').external_attr>>16&0o111)
if __name__=='__main__':unittest.main()
