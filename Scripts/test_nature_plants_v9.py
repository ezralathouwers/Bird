"""Validate plant append-only data, real media cells and evidence annotations."""
import hashlib,importlib.util,json,re,unittest
from pathlib import Path
from urllib.parse import urlparse
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('plants',ROOT/'Scripts/extend_nature_plants_v9.py');plants=importlib.util.module_from_spec(spec);spec.loader.exec_module(plants)

class PlantExpansionTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.entries,cls.report=plants.build()
  cls.base=json.loads((ROOT/'Docs/Data/NaturePlantsCuratedV8.json').read_text())
  cls.provenance=json.loads((ROOT/'BirdingCompanion/Resources/NatureArtworkProvenance.json').read_text())
 def test_rebuild_is_identical_and_existing_fifty_five_are_unchanged(self):
  self.assertEqual(self.entries,json.loads((ROOT/'BirdingCompanion/Resources/NatureElements.json').read_text()))
  self.assertEqual(self.report,json.loads((ROOT/'Docs/NaturePlantExpansionV9_20261229.json').read_text()))
  self.assertEqual(self.entries[:55],self.base);self.assertEqual(len(self.entries),80)
 def test_unique_stable_ids_and_complete_information(self):
  self.assertEqual(len({p['id'] for p in self.entries}),80)
  for p in self.entries[55:]:
   self.assertRegex(p['id'],r'^nature:[a-z0-9-]+$')
   for field in ['dutchName','englishName','scientificName','category','summary','confusion','distributionSummary']:
    self.assertTrue(p[field],(p['id'],field))
   self.assertGreaterEqual(len(p['recognition']),3);self.assertEqual(len(p['seasons']),2)
   for season in p['seasons']:self.assertTrue(season['months'] and set(season['months'])<=set(range(1,13)))
 def test_all_new_relations_have_known_ids_and_evidence_kind(self):
  birds={b['id'] for b in json.loads((ROOT/'BirdingCompanion/Resources/WorldSpeciesCatalog.json').read_text())}
  audit={p['id']:p for p in self.report['plants']}
  self.assertEqual(self.report['addedBirdLinks'],54);self.assertEqual(self.report['totalBirdLinks'],247)
  for p in self.entries[55:]:
   self.assertTrue(p['relations']);self.assertEqual(len({r['speciesID'] for r in p['relations']}),len(p['relations']))
   for relation,entry in zip(p['relations'],audit[p['id']]['relations']):
    self.assertIn(relation['speciesID'],birds);self.assertEqual(relation['speciesID'],entry['speciesID'])
    self.assertIn(entry['evidenceLevel'],['species-explicit','ecological-context'])
    if entry['evidenceLevel']=='ecological-context':self.assertIn('kan',relation['detail'].casefold())
   for source in p['sources']:self.assertEqual(urlparse(source['url']).scheme,'https')
 def test_every_new_species_has_three_distinct_nonoverlapping_roles(self):
  used=set()
  for p in self.entries[55:]:
   self.assertEqual(set(p['artworkRegions']),{'leaf','dynamic','study'})
   for role,r in p['artworkRegions'].items():
    self.assertGreater(r['width'],0);self.assertGreater(r['height'],0)
    self.assertGreaterEqual(r['x'],0);self.assertGreaterEqual(r['y'],0)
    self.assertLessEqual(r['x']+r['width'],1);self.assertLessEqual(r['y']+r['height'],1)
    key=(p['artworkAtlas'],r['x'],r['y'],r['width'],r['height'])
    self.assertNotIn(key,used);used.add(key)
  self.assertEqual(len(used),75)
 def test_alpha_and_all_seventy_five_role_edges_are_clear(self):
  images={}
  for p in self.entries[55:]:
   name=p['artworkAtlas'];path=ROOT/'BirdingCompanion/Resources/Assets.xcassets'/(name+'.imageset')/'illustration.png'
   if name not in images:
    im=Image.open(path);self.assertEqual(im.mode,'RGBA');self.assertEqual(im.getchannel('A').getextrema()[0],0);images[name]=im
   im=images[name];a=im.getchannel('A')
   for role,r in p['artworkRegions'].items():
    x,y=round(r['x']*im.width),round(r['y']*im.height);w,h=round(r['width']*im.width),round(r['height']*im.height)
    edges=[a.getpixel((xx,yy)) for xx in [x,x+w-1] for yy in range(y,y+h)]
    edges += [a.getpixel((xx,yy)) for yy in [y,y+h-1] for xx in range(x,x+w)]
    self.assertLessEqual(max(edges),8,(p['id'],role))
    self.assertGreater(a.crop((x,y,x+w,y+h)).getextrema()[1],128)
 def test_provenance_binds_all_new_roles_without_claiming_independent_review(self):
  by_id={r.get('id'):r for r in self.provenance}
  for p in self.entries[55:]:
   r=by_id[p['id']];self.assertEqual(r['regions'],p['artworkRegions']);self.assertFalse(r['independentBotanicalReview'])
   self.assertEqual(hashlib.sha256((ROOT/r['file']).read_bytes()).hexdigest(),r['sha256'])
 def test_lizard_crop_is_a_separate_cell_from_the_wheat_roles(self):
  foods=json.loads((ROOT/'BirdingCompanion/Resources/NatureFoods.json').read_text());frog=next(f for f in foods if f['id']=='food:amphibians-reptiles')
  self.assertEqual(frog['artworkAsset'],'nature-v9-atlas-13');r=frog['artworkRegion'];self.assertEqual(r['y'],.5)
  self.assertTrue(all(p['artworkRegions']['dynamic']['y']==0 for p in self.entries if p.get('artworkAtlas')==frog['artworkAsset']))
  im=Image.open(ROOT/'BirdingCompanion/Resources/Assets.xcassets/nature-v9-atlas-13.imageset/illustration.png');a=im.getchannel('A');w,h=im.width//3,im.height//2
  self.assertGreater(a.crop((w,h,2*w,2*h)).getextrema()[1],128)
  self.assertLessEqual(a.crop((0,h,w,2*h)).getextrema()[1],8);self.assertLessEqual(a.crop((2*w,h,3*w,2*h)).getextrema()[1],8)

if __name__=='__main__':unittest.main()
