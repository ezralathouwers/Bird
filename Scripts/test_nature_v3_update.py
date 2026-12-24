import hashlib,json,subprocess,tempfile,unittest,zipfile
from pathlib import Path
from PIL import Image
import install_nature_v3_update as updater
from build_nature_v3_update_bundle import BASE,V1,OLDER,SOURCES,TARGET

ROOT=Path(__file__).resolve().parents[1]
PLAN=json.loads((ROOT/'Docs/NatureV3UpdateFiles20261224.json').read_text())
class NatureV3UpdateTests(unittest.TestCase):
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
 def test_upgrade_v2_preserves_statuses_signing_and_original_branches(self):
  project=self.fixture();history=(project/'observations-v1.json').read_bytes();pbx=(project/'BirdingCompanion.xcodeproj/project.pbxproj').read_bytes()
  branch=project/'BirdingCompanion/Resources/Assets.xcassets/nature-quercus-robur.imageset/illustration.png';old=branch.read_bytes()
  self.assertEqual(updater.apply(project),5)
  self.assertEqual(updater.apply(project),0)
  self.assertEqual((project/'observations-v1.json').read_bytes(),history)
  self.assertEqual((project/'BirdingCompanion.xcodeproj/project.pbxproj').read_bytes(),pbx)
  self.assertEqual(branch.read_bytes(),old)
  self.assertEqual((project/'BirdingCompanion/Resources/PrivateBirdLifeRanges/private.bin').read_bytes(),b'owner private maps')
  self.assertEqual((project/'BirdingCompanion/Resources/Assets.xcassets/owner-bird.imageset/image.png').read_bytes(),b'owner bird')
 def test_cumulative_install_over_pre_nature_version(self):
  project=self.fixture(OLDER)
  self.assertEqual(updater.apply(project),72)
  self.assertEqual(updater.apply(project),0)
  self.assertIn('OWNTEAM',(project/'BirdingCompanion.xcodeproj/project.pbxproj').read_text())
 def test_cumulative_install_over_v1(self):
  project=self.fixture(V1)
  self.assertEqual(updater.apply(project),47)
  self.assertEqual(updater.apply(project),0)
 def test_pending_v2_update_requires_original_recovery(self):
  project=self.fixture();pending=project/'.artwork-api/pending-nature-v2-update.json'
  pending.parent.mkdir();pending.write_text('{}')
  before=(project/'BirdingCompanion/Features/Nature/NatureViews.swift').read_bytes()
  with self.assertRaisesRegex(ValueError,'onderbroken Natuurverbanden-v2'):updater.apply(project)
  self.assertEqual((project/'BirdingCompanion/Features/Nature/NatureViews.swift').read_bytes(),before)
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
  self.assertFalse((project/'.artwork-api/pending-nature-v3-update.json').exists())
 def test_each_species_has_distinct_leaf_tree_and_retained_branch_originals(self):
  plants=json.loads((ROOT/'BirdingCompanion/Resources/NatureElements.json').read_text())
  metadata=json.loads((ROOT/'BirdingCompanion/Resources/NatureArtworkProvenance.json').read_text())
  self.assertEqual(len(metadata),30);self.assertEqual(len({r['sha256'] for r in metadata}),30)
  for p in plants:
   for suffix in ['', '-leaf','-dynamic']:
    asset=p['id'].replace(':','-')+suffix+'.imageset/illustration.png'
    row=next(r for r in metadata if r['file'].endswith(asset));file=ROOT/row['file']
    self.assertEqual(hashlib.sha256(file.read_bytes()).hexdigest(),row['sha256'])
    with Image.open(file) as im:
     self.assertEqual(im.mode,'RGBA');self.assertEqual(im.getchannel('A').getextrema()[0],0)
     box=im.getchannel('A').point(lambda n:255 if n>8 else 0).getbbox()
     self.assertGreater(box[1],0);self.assertLess(box[2],im.width)
 def test_download_bundle_has_exact_complete_payload_and_executable_launcher(self):
  with zipfile.ZipFile(ROOT/'Scripts'/TARGET) as z:
   self.assertIsNone(z.testzip())
   for rel,row in PLAN['files'].items():self.assertEqual(hashlib.sha256(z.read('Birder-Natuurverbanden-v3-update/'+rel)).hexdigest(),row['sha256'])
   self.assertTrue(z.getinfo('Birder-Natuurverbanden-v3-update/Scripts/Installeer-Natuurverbanden-v3.command').external_attr>>16&0o111)
if __name__=='__main__':unittest.main()
