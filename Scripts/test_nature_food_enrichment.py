"""Validate source matching, biological granularity and reproducible food data."""
import collections, csv, hashlib, importlib.util, json, tempfile, unittest
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('enrich', ROOT/'Scripts/enrich_nature_foods.py')
enrich=importlib.util.module_from_spec(spec);spec.loader.exec_module(enrich)

def bird(id,name,english='Example',family='Family',aliases=None):
    return dict(id=id,scientificName=name,englishName=english,family=family,aliases=aliases or [])
def row(name,english='Example',family='Family'):
    return dict(Scientific=name,English=english,BLFamilyLatin=family,**{'Diet-Certainty':'A'})

class EnrichmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.foods,cls.report=enrich.build()
    def test_scientific_name_has_priority_over_common_name(self):
        matches=enrich.match_species([bird('a','Genus alpha','Wrong name')],[row('Genus alpha','Old name')])
        self.assertEqual(matches['a'][1],'scientific-name')
    def test_explicit_synonym_matches_family(self):
        b=bird('a','Newgenus alpha','New common name',aliases=['Oldgenus alpha|Other name'])
        matches=enrich.match_species([b],[row('Oldgenus alpha','Old name')])
        self.assertEqual(matches['a'][1],'catalog-synonym')
    def test_common_name_needs_matching_family(self):
        self.assertFalse(enrich.match_species([bird('a','Newgenus alpha',family='Other')],[row('Oldgenus alpha')]))
    def test_ambiguous_synonym_does_not_assign_first_species(self):
        birds=[bird('a','A alpha','First',aliases=['Old alpha']),bird('b','B beta','Second',aliases=['Old alpha'])]
        self.assertFalse(enrich.match_species(birds,[row('Old alpha','Unrelated')]))
        self.assertFalse(enrich.match_species(list(reversed(birds)),[row('Old alpha','Unrelated')]))
    def test_source_for_exact_modern_species_not_reused_for_another_split(self):
        birds=[bird('a','Old alpha','First'),bird('b','New beta','Second',aliases=['Old alpha'])]
        self.assertEqual(set(enrich.match_species(birds,[row('Old alpha','Second')])),{'a'})
    def test_no_genus_family_or_epithet_diet_inference(self):
        self.assertFalse(enrich.match_species([bird('a','Genus alpha','Different')],[row('Genus beta','Other')]))
        self.assertFalse(enrich.match_species([bird('a','New alpha','Different')],[row('Old alpha','Other')]))
    def test_rebuild_is_identical_and_retains_every_curated_membership(self):
        self.assertEqual(self.foods,json.loads((ROOT/'BirdingCompanion/Resources/NatureFoods.json').read_text()))
        self.assertEqual(self.report,json.loads((ROOT/'Docs/NatureFoodCoverage20261229.json').read_text()))
        current={f['id']:f for f in self.foods}
        for old in json.loads((ROOT/'Docs/Data/NatureFoodsCuratedV6.json').read_text()):
            self.assertTrue(set(old['speciesIDs'])<=set(current[old['id']]['speciesIDs']))
            self.assertEqual(old.get('artworkAsset'),current[old['id']].get('artworkAsset'))
            self.assertEqual(old.get('artworkRegion'),current[old['id']].get('artworkRegion'))
    def test_source_categories_are_not_narrowed_to_specific_prey_or_host_plants(self):
        self.assertEqual(enrich.DIET_TO_FOOD['Diet-Inv'],'food:invertebrates')
        self.assertEqual(enrich.DIET_TO_FOOD['Diet-Vend'],'food:birds-mammals')
        self.assertNotIn('food:insects',enrich.DIET_TO_FOOD.values())
        self.assertNotIn('food:small-mammals',enrich.DIET_TO_FOOD.values())
        self.assertNotIn('food:crustaceans',enrich.DIET_TO_FOOD.values())
    def test_every_imported_link_has_positive_source_evidence_and_preserves_certainty(self):
        with (ROOT/'Docs/Data/EltonTraits/BirdFuncDat.txt').open(encoding='cp1252') as handle:
            rows={r['Scientific']:r for r in csv.DictReader(handle,delimiter='\t') if r.get('Scientific')}
        for entry in self.report['matches']:
            source=rows[entry['sourceScientificName']]
            self.assertEqual(entry['sourceCertainty'],source['Diet-Certainty'])
            expected={food for column,food in enrich.DIET_TO_FOOD.items() if int(source[column])>0}
            self.assertEqual(set(entry['foodIDs']),expected)
        self.assertEqual(len({entry['sourceScientificName'] for entry in self.report['matches']}),len(self.report['matches']))
    def test_all_ids_unique_known_and_coverage_reconciles(self):
        ids={b['id'] for b in json.loads((ROOT/'BirdingCompanion/Resources/WorldSpeciesCatalog.json').read_text())}
        self.assertEqual(len(self.foods),24)
        covered=set()
        for food in self.foods:
            self.assertEqual(len(set(food['speciesIDs'])),len(food['speciesIDs']))
            self.assertTrue(set(food['speciesIDs'])<=ids);covered.update(food['speciesIDs'])
        self.assertEqual(len(covered),self.report['coveredBirds'])
        self.assertEqual(covered|{r['speciesID'] for r in self.report['uncovered']},ids)
        self.assertFalse(covered&{r['speciesID'] for r in self.report['uncovered']})
    def test_new_atlas_has_zero_alpha_and_transparent_crop_gutters(self):
        image=Image.open(ROOT/'BirdingCompanion/Resources/Assets.xcassets/food-atlas-v7.imageset/illustration.png')
        self.assertEqual(image.mode,'RGBA');alpha=image.getchannel('A');self.assertEqual(alpha.getextrema()[0],0)
        for cell in range(9):
            x0,y0=(cell%3)*image.width//3,(cell//3)*image.height//3
            x1,y1=x0+image.width//3-1,y0+image.height//3-1
            edges=[alpha.getpixel((x,y)) for x in [x0,x1] for y in range(y0,y1+1)]
            edges += [alpha.getpixel((x,y)) for y in [y0,y1] for x in range(x0,x1+1)]
            self.assertLess(max(edges),32)

if __name__=='__main__':unittest.main()
