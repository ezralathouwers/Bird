"""Verify the delivered v7 ZIP by installing it into an isolated v6 project."""
import ast, hashlib, importlib.util, json, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ZIP = ROOT / 'Scripts/Birder-Feedback-v7.1-update-20261229.zip'
FIXTURE = json.loads((ROOT / 'Docs/FeedbackV7BaseFixture20261229.json').read_text())
PREFIX = 'Birder-Feedback-v7.1-update/'

class FeedbackV71Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.unpacked = tempfile.TemporaryDirectory()
        with zipfile.ZipFile(ZIP) as archive: archive.extractall(cls.unpacked.name)
        cls.package = Path(cls.unpacked.name) / PREFIX
        cls.plan = json.loads((cls.package / 'Docs/FeedbackV71UpdateFiles20261229.json').read_text())
        sys.path.insert(0, str(cls.package / 'Scripts'))
        spec = importlib.util.spec_from_file_location('feedback_v7_updater', cls.package / 'Scripts/install_feedback_v71_update.py')
        cls.updater = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.updater)
    @classmethod
    def tearDownClass(cls): cls.unpacked.cleanup()
    def fixture(self):
        temp = tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        project = Path(temp.name)
        for rel, text in FIXTURE['files'].items():
            target = project / rel; target.parent.mkdir(parents=True, exist_ok=True); target.write_text(text)
        pbx = project / 'BirdingCompanion.xcodeproj/project.pbxproj'
        pbx.write_text(pbx.read_text().replace('org.example.BirdingCompanion', 'be.owner.Birder').replace('CODE_SIGN_STYLE = Automatic;', 'CODE_SIGN_STYLE = Automatic; DEVELOPMENT_TEAM = OWNTEAM;'))
        for rel, blob in [
            ('observations-v1.json', b'{"observations":[],"natureSeen":[{"id":"nature:quercus-robur","seenAt":123}]}'),
            ('BirdingCompanion/Resources/PrivateBirdLifeRanges/private.bin', b'owner private maps'),
            ('BirdingCompanion/Resources/Assets.xcassets/birdnet-v3-BN08959-dynamic.imageset/illustration.png', b'owner previous kittiwake'),
            ('BirdingCompanion/Resources/Assets.xcassets/birdnet-v3-BN02906-dynamic-v5.imageset/illustration.png', b'owner corrected blue jay'),
            ('BirdingCompanion/Resources/Assets.xcassets/nature-quercus-robur-leaf.imageset/illustration.png', b'owner plant')
        ]:
            target = project / rel; target.parent.mkdir(parents=True, exist_ok=True); target.write_bytes(blob)
        return project
    def test_exact_package_crc_hashes_python_syntax_and_launcher(self):
        with zipfile.ZipFile(ZIP) as archive:
            self.assertIsNone(archive.testzip()); self.assertEqual(len(self.plan['files']), 5)
            for rel, row in self.plan['files'].items():
                self.assertEqual(hashlib.sha256(archive.read(PREFIX + rel)).hexdigest(), row['sha256'])
            info = archive.getinfo(PREFIX + 'Scripts/Installeer-Feedback-v7.1.command')
            self.assertTrue(info.external_attr >> 16 & 0o111)
            self.assertTrue(all(rel.startswith('BirdingCompanion/') for rel in self.plan['files']))
            self.assertFalse(any(name.startswith(PREFIX + 'Tests/') for name in archive.namelist()))
        for source in (self.package / 'Scripts').glob('*.py'): ast.parse(source.read_text())
        subprocess.run(['bash', '-n', str(self.package / 'Scripts/Installeer-Feedback-v7.1.command')], check=True)
    def test_install_idempotency_owner_records_signing_maps_and_previous_art(self):
        project = self.fixture()
        owners = {p: p.read_bytes() for p in project.rglob('*') if p.is_file() and (p.name == 'observations-v1.json' or p.suffix in ['.png', '.bin', '.pbxproj'])}
        self.assertEqual(self.updater.apply(project), 5)
        self.assertEqual(self.updater.apply(project), 0)
        for path, blob in owners.items(): self.assertEqual(path.read_bytes(), blob)
    def test_unknown_local_source_stops_before_writing(self):
        project = self.fixture(); target = project / 'BirdingCompanion/Features/Nature/NatureViews.swift'
        target.write_text('// owner changed this source')
        with self.assertRaisesRegex(ValueError, 'Onbekende'): self.updater.apply(project)
        self.assertEqual(target.read_text(), '// owner changed this source')
        self.assertFalse((project / 'BirdingCompanion/Resources/Assets.xcassets/food-atlas-v7.imageset').exists())
    def test_interruption_restores_sources_progress_and_removes_new_asset_directories(self):
        project = self.fixture(); before = {p: p.read_bytes() for p in project.rglob('*') if p.is_file()}
        writes = 0
        def interrupt():
            nonlocal writes
            writes += 1
            if writes == 4: raise RuntimeError('interrupted after new artwork')
        with self.assertRaises(RuntimeError): self.updater.apply(project, after_write=interrupt)
        for path, blob in before.items(): self.assertEqual(path.read_bytes(), blob)
        self.assertFalse((project / '.artwork-api/pending-feedback-v7-update.json').exists())
        for name in ['food-atlas-v7']:
            self.assertFalse((project / 'BirdingCompanion/Resources/Assets.xcassets' / (name + '.imageset')).exists())
    def test_unfinished_earlier_updates_are_blocked(self):
        for name in ['feedback-v6', 'feedback-v5', 'nature-v4']:
            project = self.fixture(); pending = project / ('.artwork-api/pending-' + name + '-update.json')
            pending.parent.mkdir(); pending.write_text('{}')
            with self.assertRaisesRegex(ValueError, 'onderbroken'): self.updater.apply(project)
    def test_existing_memberships_retained_and_all_ids_valid(self):
        before = json.loads(FIXTURE['files']['BirdingCompanion/Resources/NatureFoods.json'])
        after = json.loads((self.package / 'BirdingCompanion/Resources/NatureFoods.json').read_text())
        current = {row['id']: row for row in after}
        self.assertEqual(len(after),24)
        for old in before:
            self.assertTrue(set(old['speciesIDs']) <= set(current[old['id']]['speciesIDs']))
            self.assertEqual(old.get('artworkAsset'),current[old['id']].get('artworkAsset'))
            self.assertEqual(old.get('artworkRegion'),current[old['id']].get('artworkRegion'))
        self.assertEqual(sum(len(f['speciesIDs']) for f in after), 19737)
        self.assertEqual(len(set().union(*(set(f['speciesIDs']) for f in after))),9223)
        for food in after:
            self.assertTrue(set(food['speciesIDs']) <= set(FIXTURE['birdIDs']))
            self.assertEqual(len(food['speciesIDs']),len(set(food['speciesIDs'])))
    def test_originals_alpha_atlas_separation_and_provenance(self):
        records = json.loads((self.package / 'Docs/FEEDBACK_V7_ARTWORK_20261229.json').read_text())
        self.assertEqual(len(records), 1)
        for row in records:
            path = self.package / row['path']
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), row['sha256'])
            image = Image.open(path)
            self.assertEqual(image.mode, 'RGBA'); self.assertEqual(image.getchannel('A').getextrema()[0], 0)
            self.assertFalse(row['visualReview']['independentReview'])
        # Every illustrated object remains inside its crop, even fine appendages.
        image = Image.open(self.package / records[0]['path']); alpha = image.getchannel('A')
        for cell in range(9):
            x0, y0 = (cell % 3) * image.width // 3, (cell // 3) * image.height // 3
            x1, y1 = x0 + image.width // 3 - 1, y0 + image.height // 3 - 1
            edges = [alpha.getpixel((x, y)) for x in [x0, x1] for y in range(y0, y1+1)]
            edges += [alpha.getpixel((x, y)) for y in [y0, y1] for x in range(x0, x1+1)]
            self.assertLess(max(edges), 32, f'Food cell {cell} has solid artwork on crop edge')
    def test_changed_download_payload_aborts_before_modifying_project(self):
        project = self.fixture()
        path = self.package / 'BirdingCompanion/Models/NatureElement.swift'; blob = path.read_bytes()
        try:
            path.write_bytes(blob + b'// tampered')
            with self.assertRaisesRegex(ValueError, 'Downloadbestand gewijzigd'): self.updater.apply(project)
        finally: path.write_bytes(blob)
        self.assertEqual((project / 'BirdingCompanion/Models/NatureElement.swift').read_text(), FIXTURE['files']['BirdingCompanion/Models/NatureElement.swift'])

    def test_owner_test_file_never_blocks_or_changes(self):
        for blob in [b'// locally adapted owner tests\n', b'\xff\x00owner test bytes', None]:
            with self.subTest(blob=blob):
                project = self.fixture()
                path = project / 'Tests/Phase1Tests.swift'
                if blob is None: path.unlink()
                else: path.write_bytes(blob)
                self.assertEqual(self.updater.apply(project), 5)
                self.assertEqual(self.updater.apply(project), 0)
                if blob is None: self.assertFalse(path.exists())
                else: self.assertEqual(path.read_bytes(), blob)
    def test_existing_original_v6_tests_are_kept(self):
        project = self.fixture()
        path = project / 'Tests/Phase1Tests.swift'
        original = path.read_bytes()
        self.assertEqual(self.updater.apply(project), 5)
        self.assertEqual(path.read_bytes(), original)
    def test_rollback_preserves_locally_adapted_tests(self):
        project = self.fixture()
        path = project / 'Tests/Phase1Tests.swift'
        original = b'// owner tests before an interrupted update\n'
        path.write_bytes(original)
        writes = 0
        def interrupt():
            nonlocal writes
            writes += 1
            if writes == 4: raise RuntimeError('interrupted')
        with self.assertRaises(RuntimeError): self.updater.apply(project, after_write=interrupt)
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual((project / 'BirdingCompanion/Features/Nature/NatureViews.swift').read_text(),
                         FIXTURE['files']['BirdingCompanion/Features/Nature/NatureViews.swift'])

    def test_app_payload_is_identical_to_original_v7(self):
        previous = json.loads((ROOT / 'Docs/FeedbackV7UpdateFiles20261229.json').read_text())
        for rel, record in self.plan['files'].items():
            self.assertEqual(record, previous['files'][rel])
    def test_non_app_payload_is_rejected_before_writing(self):
        project = self.fixture()
        plan_path = self.package / 'Docs/FeedbackV71UpdateFiles20261229.json'
        original = plan_path.read_bytes()
        plan = json.loads(original)
        plan['files']['Tests/Phase1Tests.swift'] = {'sha256': 'irrelevant', 'knownOld': [], 'requiredExisting': False}
        try:
            plan_path.write_text(json.dumps(plan))
            with self.assertRaisesRegex(ValueError, 'buiten BirdingCompanion'):
                self.updater.apply(project)
        finally:
            plan_path.write_bytes(original)
        self.assertEqual((project / 'BirdingCompanion/Models/NatureElement.swift').read_text(),
                         FIXTURE['files']['BirdingCompanion/Models/NatureElement.swift'])

if __name__ == '__main__': unittest.main()
