"""Verify the exact downloadable v5 package against an isolated v4 project."""
import ast, hashlib, importlib.util, json, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ZIP = ROOT / 'Scripts/Birder-Feedback-v5-update-20261227.zip'
FIXTURE = json.loads((ROOT / 'Docs/FeedbackV5BaseFixture20261227.json').read_text())
PREFIX = 'Birder-Feedback-v5-update/'

class FeedbackV5Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.unpacked = tempfile.TemporaryDirectory()
        with zipfile.ZipFile(ZIP) as archive:
            archive.extractall(cls.unpacked.name)
        cls.package = Path(cls.unpacked.name) / PREFIX
        cls.plan = json.loads((cls.package / 'Docs/FeedbackV5UpdateFiles20261227.json').read_text())
        sys.path.insert(0, str(cls.package / 'Scripts'))
        spec = importlib.util.spec_from_file_location('feedback_v5_updater', cls.package / 'Scripts/install_feedback_v5_update.py')
        cls.updater = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.updater)
    @classmethod
    def tearDownClass(cls):
        cls.unpacked.cleanup()
    def fixture(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        project = Path(temp.name)
        for rel, text in FIXTURE['files'].items():
            target = project / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text)
        pbx = project / 'BirdingCompanion.xcodeproj/project.pbxproj'
        pbx.write_text(pbx.read_text().replace('org.example.BirdingCompanion', 'be.owner.Birder').replace('CODE_SIGN_STYLE = Automatic;', 'CODE_SIGN_STYLE = Automatic; DEVELOPMENT_TEAM = OWNTEAM;'))
        for rel, blob in [
            ('observations-v1.json', b'{"observations":[],"natureSeen":[{"id":"nature:quercus-robur","seenAt":123}]}'),
            ('BirdingCompanion/Resources/PrivateBirdLifeRanges/private.bin', b'owner private maps'),
            ('BirdingCompanion/Resources/Assets.xcassets/birdnet-v3-BN02906-dynamic.imageset/illustration.png', b'owner old blue jay'),
            ('BirdingCompanion/Resources/Assets.xcassets/nature-quercus-robur-leaf.imageset/illustration.png', b'owner existing plant')
        ]:
            target = project / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(blob)
        return project
    def test_exact_package_hashes_crc_python_syntax_and_executable_launcher(self):
        with zipfile.ZipFile(ZIP) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(len(self.plan['files']), 42)
            for rel, row in self.plan['files'].items():
                self.assertEqual(hashlib.sha256(archive.read(PREFIX + rel)).hexdigest(), row['sha256'])
            info = archive.getinfo(PREFIX + 'Scripts/Installeer-Feedback-v5.command')
            self.assertTrue(info.external_attr >> 16 & 0o111)
        for source in (self.package / 'Scripts').glob('*.py'):
            ast.parse(source.read_text())
        subprocess.run(['bash', '-n', str(self.package / 'Scripts/Installeer-Feedback-v5.command')], check=True)
    def test_install_preserves_owner_files_seen_status_signing_and_previous_jay(self):
        project = self.fixture()
        owners = {p: p.read_bytes() for p in project.rglob('*') if p.is_file() and (p.name == 'observations-v1.json' or p.suffix in ['.png', '.bin', '.pbxproj'])}
        self.assertEqual(self.updater.apply(project), 42)
        self.assertEqual(self.updater.apply(project), 0)
        for path, blob in owners.items():
            self.assertEqual(path.read_bytes(), blob)
    def test_unknown_local_source_stops_before_new_artwork(self):
        project = self.fixture()
        target = project / 'BirdingCompanion/Features/Nature/NatureViews.swift'
        target.write_text('// owner changed this source')
        with self.assertRaisesRegex(ValueError, 'Onbekende'):
            self.updater.apply(project)
        self.assertEqual(target.read_text(), '// owner changed this source')
        self.assertFalse((project / 'BirdingCompanion/Resources/Assets.xcassets/food-fruit.imageset').exists())
    def test_interruption_restores_original_sources_and_progress(self):
        project = self.fixture()
        before = {p: p.read_bytes() for p in project.rglob('*') if p.is_file()}
        def interrupt():
            raise RuntimeError('interrupted')
        with self.assertRaises(RuntimeError):
            self.updater.apply(project, after_write=interrupt)
        for path, blob in before.items():
            self.assertEqual(path.read_bytes(), blob)
        self.assertFalse((project / '.artwork-api/pending-feedback-v5-update.json').exists())
        self.assertFalse((project / 'BirdingCompanion/Resources/Assets.xcassets/food-fruit.imageset').exists())
    def test_unfinished_v4_must_be_recovered_first(self):
        project = self.fixture()
        pending = project / '.artwork-api/pending-nature-v4-update.json'
        pending.parent.mkdir()
        pending.write_text('{}')
        with self.assertRaisesRegex(ValueError, 'onderbroken Natuurverbanden-v4'):
            self.updater.apply(project)
    def test_catalog_links_and_existing_records_remain_valid(self):
        plants = json.loads((self.package / 'BirdingCompanion/Resources/NatureElements.json').read_text())
        foods = json.loads((self.package / 'BirdingCompanion/Resources/NatureFoods.json').read_text())
        self.assertEqual(len(plants), 30)
        self.assertEqual(len(foods), 15)
        self.assertEqual(len({p['id'] for p in plants}), 30)
        self.assertEqual(len({p['id'] for p in foods}), 15)
        bird_ids = set(FIXTURE['birdIDs'])
        self.assertEqual(sum(len(p['relations']) for p in plants), 144)
        self.assertEqual(sum(len(f['speciesIDs']) for f in foods), 248)
        for plant in plants:
            self.assertEqual(len({r['speciesID'] for r in plant['relations']}), len(plant['relations']))
            self.assertTrue({r['speciesID'] for r in plant['relations']} <= bird_ids)
        for food in foods:
            self.assertTrue(set(food['speciesIDs']) <= bird_ids)
            name = food.get('artworkAsset', food['id'].replace(':', '-'))
            self.assertTrue((self.package / ('BirdingCompanion/Resources/Assets.xcassets/' + name + '.imageset/illustration.png')).is_file())
        old = json.loads(FIXTURE['files']['BirdingCompanion/Resources/NatureElements.json'])
        by_id = {p['id']: p for p in plants}
        for previous in old:
            current = by_id[previous['id']]
            for key, value in previous.items():
                if key == 'relations':
                    for relation in value:
                        self.assertIn(relation, current['relations'])
                else:
                    self.assertEqual(current[key], value)
        previous_foods = json.loads(FIXTURE['files']['BirdingCompanion/Resources/NatureFoods.json'])
        for previous in previous_foods:
            current = next(f for f in foods if f['id'] == previous['id'])
            self.assertTrue(set(previous['speciesIDs']) <= set(current['speciesIDs']))
    def test_new_originals_are_transparent_intact_and_panels_do_not_cut_tissue(self):
        metadata = json.loads((self.package / 'Docs/FEEDBACK_V5_ARTWORK_20261227.json').read_text())
        self.assertEqual(len(metadata), 16)
        for row in metadata:
            path = self.package / row['file']
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), row['sha256'])
            with Image.open(path) as image:
                self.assertEqual(image.mode, 'RGBA')
                alpha = image.getchannel('A')
                self.assertEqual(alpha.getextrema()[0], 0)
                box = alpha.point(lambda value: 255 if value > 8 else 0).getbbox()
                self.assertEqual(list(box), row['alphaBounds'])
                self.assertGreater(box[0], 0); self.assertGreater(box[1], 0)
                self.assertLess(box[2], image.width); self.assertLess(box[3], image.height)
                for region in row.get('regions', {}).values():
                    self.assertGreater(region['width'], 0)
                    self.assertGreaterEqual(region['x'], 0)
                    self.assertLessEqual(region['x'] + region['width'], 1)
                    x0 = round(region['x'] * image.width)
                    x1 = min(image.width - 1, round((region['x'] + region['width']) * image.width) - 1)
                    self.assertFalse(any(alpha.getpixel((x, y)) > 32 for x in [x0, x1] for y in range(image.height)))
        previous = json.loads(FIXTURE['files']['BirdingCompanion/Resources/NatureArtworkProvenance.json'])
        current = json.loads((self.package / 'BirdingCompanion/Resources/NatureArtworkProvenance.json').read_text())
        self.assertEqual(current[:40], previous)

if __name__ == '__main__':
    unittest.main()
