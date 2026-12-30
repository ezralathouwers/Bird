"""Validate plant append-only data, real media cells and evidence annotations."""
import hashlib,importlib.util,json,re,unittest
from pathlib import Path
from urllib.parse import urlparse
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('plants',ROOT/'Scripts/extend_nature_plants_v11.py');plants=importlib.util.module_from_spec(spec);spec.loader.exec_module(plants)

class PlantExpansionTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.entries,cls.report=plants.build()
  cls.base=json.loads((ROOT/'Docs/Data/NaturePlantsCuratedV10.json').read_text())
  cls.provenance=json.loads((ROOT/'BirdingCompanion/Resources/NatureArtworkProvenance.json').read_text())
 def test_rebuild_is_identical_and_existing_content_are_unchanged(self):
  self.assertEqual(self.entries,json.loads((ROOT/'BirdingCompanion/Resources/NatureElements.json').read_text()))
  self.assertEqual(self.report,json.loads((ROOT/'Docs/NaturePlantExpansionV11_20261230.json').read_text()))
  def content(p):return {k:v for k,v in p.items() if k not in ['artworkAtlas','artworkRegions']}
  self.assertEqual([content(p) for p in self.entries[:105]],[content(p) for p in self.base]);self.assertEqual(len(self.entries),130)
 def test_unique_stable_ids_and_complete_information(self):
  self.assertEqual(len({p['id'] for p in self.entries}),130)
  for p in self.entries[105:]:
   self.assertRegex(p['id'],r'^nature:[a-z0-9-]+$')
   for field in ['dutchName','englishName','scientificName','category','summary','confusion','distributionSummary']:
    self.assertTrue(p[field],(p['id'],field))
   self.assertGreaterEqual(len(p['recognition']),3);self.assertEqual(len(p['seasons']),2)
   for season in p['seasons']:self.assertTrue(season['months'] and set(season['months'])<=set(range(1,13)))
 def test_all_new_relations_have_known_ids_and_evidence_kind(self):
  birds={b['id'] for b in json.loads((ROOT/'BirdingCompanion/Resources/WorldSpeciesCatalog.json').read_text())}
  audit={p['id']:p for p in self.report['plants']}
  self.assertEqual(self.report['addedBirdLinks'],51);self.assertEqual(self.report['totalBirdLinks'],349)
  for p in self.entries[105:]:
   self.assertTrue(p['relations']);self.assertEqual(len({r['speciesID'] for r in p['relations']}),len(p['relations']))
   for relation,entry in zip(p['relations'],audit[p['id']]['relations']):
    self.assertIn(relation['speciesID'],birds);self.assertEqual(relation['speciesID'],entry['speciesID'])
    self.assertIn(entry['evidenceLevel'],['species-explicit','ecological-context'])
    if entry['evidenceLevel']=='ecological-context':self.assertIn('kan',relation['detail'].casefold())
   for source in p['sources']:self.assertEqual(urlparse(source['url']).scheme,'https')
 def test_every_new_species_has_three_distinct_nonoverlapping_roles(self):
  used=set()
  for p in self.entries[105:]:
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
  for p in self.entries[105:]:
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
  for p in self.entries[105:]:
   r=by_id[p['id']];self.assertEqual(r['regions'],p['artworkRegions']);self.assertFalse(r['independentBotanicalReview'])
   self.assertEqual(hashlib.sha256((ROOT/r['file']).read_bytes()).hexdigest(),r['sha256'])
 def test_all_twenty_nine_named_repairs_have_larger_large_roles(self):
  records=json.loads((ROOT/'Docs/FEEDBACK_V11_ARTWORK.json').read_text())
  repaired=[r for r in records if 'previous' in r]
  self.assertEqual(len(repaired),29)
  for row in repaired:
   for role in ['dynamic','study']:self.assertGreaterEqual(row['previous']['roles'][role]['longSideIncrease'],1.25)
  self.assertEqual(len(records),54)

if __name__=='__main__':unittest.main()
