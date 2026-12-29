"""Rebuild sourced food memberships offline, without genus/family diet inference.

EltonTraits 1.0 originals are CC0. Taxonomy stays unchanged; matching is unique
scientific name, explicit catalog synonym, then unique English name AND family.
All matching methods and source certainty flags remain in the audit report.
No ancestral/lumped record is silently assigned to multiple modern species.
"""
import collections, csv, hashlib, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIET_TO_FOOD = {
    'Diet-Inv': 'food:invertebrates', 'Diet-Vend': 'food:birds-mammals',
    'Diet-Vect': 'food:amphibians-reptiles', 'Diet-Vfish': 'food:fish',
    'Diet-Vunk': 'food:vertebrates', 'Diet-Scav': 'food:carrion',
    'Diet-Fruit': 'food:fruit', 'Diet-Nect': 'food:nectar',
    'Diet-Seed': 'food:seeds', 'Diet-PlantO': 'food:greens'
}
DEFINITIONS = [
    ('food:invertebrates','Ongewervelden','Insecten, wormen, slakken en andere dieren zonder wervelkolom vormen een brede voedselgroep. Welke daarvan worden gegeten, verschilt per vogelsoort.','insect'),
    ('food:birds-mammals','Vogels en zoogdieren','Deze prooigroep omvat vogels en zoogdieren. Een gekoppelde vogel eet minstens één van deze groepen; niet noodzakelijk beide.','mammal'),
    ('food:amphibians-reptiles','Amfibieën en reptielen','Onder meer kikkers, salamanders, hagedissen en slangen dienen als prooi. De gegeten dieren hangen af van de vogel, zijn grootte en de omgeving.','mammal'),
    ('food:vertebrates','Gewervelde prooien','Bij deze vogels is een algemeen voedingsverband met gewervelde dieren beschreven, zonder dat de beschikbare gegevens het prooitype precies onderscheiden.','fish'),
    ('food:crustaceans','Schaaldieren','Krabben, garnalen, vlokreeftjes en andere schaaldieren zijn voedsel voor onder meer kustvogels en watervogels.','water'),
    ('food:molluscs','Weekdieren','Onder meer mosselen, kokkels, slakken en inktvissen vallen onder de weekdieren. Vogels verschillen sterk in welke daarvan zij kunnen bemachtigen.','snail'),
    ('food:waterplants','Waterplanten en algen','Bladeren, stengels, wortels en andere delen van waterplanten worden door verschillende watervogels gegeten. Ook algen kunnen een rol spelen.','water'),
    ('food:sap','Boomsappen','Suikerrijk sap uit bomen is voor sapspechten een voedselbron. Zij onderhouden kleine sapgaatjes in de bast.','water'),
    ('food:plankton','Plankton en krill','Kleine drijvende of zwemmende waterdiertjes, zoals roeipootkreeftjes en krill, voeden onder meer kleine alken en stormvogels.','water')
]
SOURCE = dict(title='Wilman et al. (2014) · EltonTraits 1.0 · CC0',url='https://doi.org/10.6084/m9.figshare.3559887.v1')

def scientific_key(name): return ' '.join(name.casefold().split())
def english_key(name): return re.sub(r'[^a-z0-9]', '', name.casefold())

def match_species(catalog, rows):
    valid = [r for r in rows if r.get('Scientific') and r.get('Diet-Certainty') in ['A','B','C','D1','D2']]
    sci = collections.defaultdict(list); eng = collections.defaultdict(list)
    for row in valid:
        sci[scientific_key(row['Scientific'])].append(row)
        eng[english_key(row['English'])].append(row)
    english_counts = collections.Counter(english_key(b['englishName']) for b in catalog)
    matches = {}; used = set()
    for method in ['scientific-name','catalog-synonym','english-name-and-family']:
        proposals = collections.defaultdict(list)
        for bird in catalog:
            if bird['id'] in matches: continue
            if method == 'scientific-name': candidates = sci[scientific_key(bird['scientificName'])]
            elif method == 'catalog-synonym':
                candidates = [r for entry in bird.get('aliases',[]) for alias in entry.split('|') for r in sci[scientific_key(alias)] if r['BLFamilyLatin'] == bird['family']]
            else:
                key = english_key(bird['englishName'])
                candidates = [r for r in eng[key] if r['BLFamilyLatin'] == bird['family']] if english_counts[key] == 1 else []
            candidates = {r['Scientific']:r for r in candidates}
            # Do not let removal of a used candidate turn an ambiguous synonym
            # into an apparently unique match.
            if len(candidates) != 1: continue
            name,row = next(iter(candidates.items()))
            if name not in used: proposals[name].append((bird,row))
        for name, candidates in proposals.items():
            if len(candidates) != 1: continue
            bird,row = candidates[0]
            matches[bird['id']] = (row,method); used.add(name)
    return matches

def build(root=ROOT):
    data = root/'Docs/Data'; raw = data/'EltonTraits/BirdFuncDat.txt'
    expected = json.loads((data/'EltonTraits/source.json').read_text())
    file = next(f for f in expected['files'] if f['name'] == raw.name)
    if hashlib.md5(raw.read_bytes()).hexdigest() != file['computed_md5']: raise ValueError('Original EltonTraits changed')
    if expected['license']['name'] != 'CC0': raise ValueError('Unexpected source license')
    with raw.open(encoding='cp1252') as handle:
        rows = list(csv.DictReader(handle, delimiter='\t'))
    catalog = json.loads((root/'BirdingCompanion/Resources/WorldSpeciesCatalog.json').read_text())
    matches = match_species(catalog, rows)
    foods = json.loads((data/'NatureFoodsCuratedV6.json').read_text())
    for index,(food_id,name,summary,icon) in enumerate(DEFINITIONS):
        foods.append(dict(id=food_id,name=name,summary=summary,speciesIDs=[],icon=icon,sources=[],artworkAsset='food-atlas-v7',artworkRegion=dict(x=(index%3)/3,y=(index//3)/3,width=1/3,height=1/3)))
    by_id = {f['id']:f for f in foods}
    # Broad source categories stay broad: do not infer a specific insect, prey,
    # fruit, tree or plant from a coarser category.
    by_id['food:seeds'].update(name='Zaden, granen en noten',summary='Zaden, graankorrels en noten bevatten veel energie. De soorten die een vogel kan eten, hangen onder meer af van zijn snavel en de beschikbaarheid door het jaar.')
    by_id['food:nectar'].update(name='Nectar, stuifmeel en plantensappen',summary='Nectar, stuifmeel en suikerrijke plantensappen vormen voedsel voor verschillende vogels. Niet elke gekoppelde soort gebruikt al deze bronnen.')
    by_id['food:greens'].update(name='Blad, gras en andere plantendelen',summary='Deze groep omvat blad, gras, scheuten, wortels, waterplanten en ander plantaardig materiaal. Welke delen worden gegeten verschilt per vogel en seizoen.')
    by_id['food:carrion'].update(name='Aas en voedselresten',summary='Dode dieren, visresten en andere achtergebleven voedselresten worden door verschillende vogels benut. Dit voedingsgedrag verschilt per plaats en seizoen.')
    membership = {f['id']:set(f['speciesIDs']) for f in foods}
    audit = []
    for bird_id,(row,method) in sorted(matches.items()):
        if sum(int(row[column]) for column in DIET_TO_FOOD) != 100: raise ValueError('Invalid source diet: '+row['Scientific'])
        added = []
        for column,food_id in DIET_TO_FOOD.items():
            if int(row[column]) > 0:
                membership[food_id].add(bird_id);added.append(food_id)
        audit.append(dict(speciesID=bird_id,sourceScientificName=row['Scientific'],matchMethod=method,sourceCertainty=row['Diet-Certainty'],sourceReference=row['Diet-Source'],foodIDs=added))
    specifics = json.loads((data/'NatureFoodSpecificLinks20261229.json').read_text())
    for record in specifics:
        birds = [b for b in catalog if b['scientificName']==record['scientificName']]
        if len(birds)!=1: raise ValueError('Specific source species not unique: '+record['scientificName'])
        for food_id in record['foodIDs']:
            membership[food_id].add(birds[0]['id'])
            if record['source'] not in by_id[food_id]['sources']: by_id[food_id]['sources'].append(record['source'])
    for food in foods:
        food['speciesIDs'] = sorted(membership[food['id']])
        if food['id'] in DIET_TO_FOOD.values() and SOURCE not in food['sources']: food['sources'].append(SOURCE)
    overrides = data/'NatureFoodArtworkOverrides.json'
    if overrides.exists():
        for food_id, fields in json.loads(overrides.read_text()).items():
            if food_id not in by_id or set(fields) != {'artworkAsset','artworkRegion'}:
                raise ValueError('Invalid food artwork override')
            region = fields['artworkRegion']
            if set(region) != {'x','y','width','height'} or not (region['x'] >= 0 and region['y'] >= 0 and region['width'] > 0 and region['height'] > 0 and region['x'] + region['width'] <= 1 and region['y'] + region['height'] <= 1):
                raise ValueError('Invalid food artwork region')
            by_id[food_id].update(fields)
    uncovered = [dict(speciesID=b['id'],scientificName=b['scientificName'],englishName=b['englishName'],extinction=b.get('extinction')) for b in catalog if not any(b['id'] in values for values in membership.values())]
    report = dict(source=SOURCE,sourceSHA256=hashlib.sha256(raw.read_bytes()).hexdigest(),license='CC0',sourceValidRecords=9993,catalogRecords=len(catalog),matchedDietRecords=len(matches),matchMethods=dict(collections.Counter(method for _,method in matches.values())),sourceCertaintyCounts=dict(collections.Counter(row['Diet-Certainty'] for row,_ in matches.values())),foodTypes=len(foods),foodBirdLinks=sum(len(f['speciesIDs']) for f in foods),coveredBirds=len(set().union(*membership.values())),uncoveredBirds=len(uncovered),uncovered=uncovered,matches=audit,notes=['Broad food source categories are not narrowed to specific prey or host plants.','Source C/D1/D2 estimates are preserved as estimates in the audit; no new family/genus diet is inferred here.','Only uniquely matching names are imported, without changing app taxonomy or persistent IDs.','No claim that all modern splits, extinct species or specific host-plant associations are covered.'])
    return foods,report

def main():
    foods,report=build()
    (ROOT/'BirdingCompanion/Resources/NatureFoods.json').write_text(json.dumps(foods,ensure_ascii=False,indent=2)+'\n')
    (ROOT/'Docs/NatureFoodCoverage20261229.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ['matches','uncovered']},indent=2))

if __name__ == '__main__': main()
