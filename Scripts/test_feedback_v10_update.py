"""Verify the delivered v10 ZIP by installing it into an isolated v9 project."""
import ast, hashlib, importlib.util, json, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ZIP = ROOT / 'Scripts/Birder-Feedback-v10-update-20261230.zip'
FIXTURE = json.loads((ROOT / 'Docs/FeedbackV10BaseFixture20261230.json').read_text())
PREFIX = 'Birder-Feedback-v10-update/'

class FeedbackV10Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.unpacked = tempfile.TemporaryDirectory()
        with zipfile.ZipFile(ZIP) as archive: archive.extractall(cls.unpacked.name)
        cls.package = Path(cls.unpacked.name) / PREFIX
        cls.plan = json.loads((cls.package / 'Docs/FeedbackV10UpdateFiles20261230.json').read_text())
        sys.path.insert(0, str(cls.package / 'Scripts'))
        spec = importlib.util.spec_from_file_location('feedback_v7_updater', cls.package / 'Scripts/install_feedback_v10_update.py')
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
            ('BirdingCompanion/Resources/Assets.xcassets/birdnet-v3-BN00755-dynamic.imageset/illustration.png', b'owner previous macaw'),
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
            self.assertIsNone(archive.testzip()); self.assertEqual(len(self.plan['files']), 28)
            for rel, row in self.plan['files'].items():
                self.assertEqual(hashlib.sha256(archive.read(PREFIX + rel)).hexdigest(), row['sha256'])
            info = archive.getinfo(PREFIX + 'Scripts/Installeer-Feedback-v10.command')
            self.assertTrue(info.external_attr >> 16 & 0o111)
            self.assertTrue(all(rel.startswith('BirdingCompanion/') for rel in self.plan['files']))
            self.assertFalse(any(name.startswith(PREFIX + 'Tests/') for name in archive.namelist()))
        for source in (self.package / 'Scripts').glob('*.py'): ast.parse(source.read_text())
        subprocess.run(['bash', '-n', str(self.package / 'Scripts/Installeer-Feedback-v10.command')], check=True)
    def test_install_idempotency_owner_records_signing_maps_and_previous_art(self):
        project = self.fixture()
        owners = {p: p.read_bytes() for p in project.rglob('*') if p.is_file() and (p.name == 'observations-v1.json' or p.suffix in ['.png', '.bin', '.pbxproj'])}
        self.assertEqual(self.updater.apply(project), 28)
        self.assertEqual(self.updater.apply(project), 0)
        for path, blob in owners.items(): self.assertEqual(path.read_bytes(), blob)
    def test_unknown_local_source_stops_before_writing(self):
        project = self.fixture(); target = project / 'BirdingCompanion/Resources/NatureElements.json'
        target.write_text('// owner changed this source')
        with self.assertRaisesRegex(ValueError, 'Onbekende'): self.updater.apply(project)
        self.assertEqual(target.read_text(), '// owner changed this source')
        self.assertFalse((project / 'BirdingCompanion/Resources/Assets.xcassets/nature-v10-atlas-01.imageset').exists())
    def test_interruption_restores_sources_progress_and_removes_new_asset_directories(self):
        project = self.fixture(); before = {p: p.read_bytes() for p in project.rglob('*') if p.is_file()}
        writes = 0
        def interrupt():
            nonlocal writes
            writes += 1
            if writes == 3: raise RuntimeError('interrupted after new artwork')
        with self.assertRaises(RuntimeError): self.updater.apply(project, after_write=interrupt)
        for path, blob in before.items(): self.assertEqual(path.read_bytes(), blob)
        self.assertFalse((project / '.artwork-api/pending-feedback-v10-update.json').exists())
        for name in ['nature-v10-atlas-'+str(i).zfill(2) for i in range(1,14)]:
            self.assertFalse((project / 'BirdingCompanion/Resources/Assets.xcassets' / (name + '.imageset')).exists())
    def test_unfinished_earlier_updates_are_blocked(self):
        for name in ['feedback-v9', 'feedback-v8', 'feedback-v7', 'feedback-v6', 'feedback-v5', 'nature-v4']:
            project = self.fixture(); pending = project / ('.artwork-api/pending-' + name + '-update.json')
            pending.parent.mkdir(); pending.write_text('{}')
            with self.assertRaisesRegex(ValueError, 'onderbroken'): self.updater.apply(project)
    def test_food_memberships_unchanged_and_plant_extension_append_only(self):
        before = json.loads(FIXTURE['files']['BirdingCompanion/Resources/NatureFoods.json'])
        project = self.fixture()
        owner_food = (project / 'BirdingCompanion/Resources/NatureFoods.json').read_bytes()
        self.updater.apply(project)
        self.assertEqual((project / 'BirdingCompanion/Resources/NatureFoods.json').read_bytes(), owner_food)
        self.assertNotIn('BirdingCompanion/Resources/NatureFoods.json', self.plan['files'])
        after = json.loads(owner_food)
        def content(rows): return [{k:v for k,v in row.items() if k not in ['artworkAsset','artworkRegion']} for row in rows]
        self.assertEqual(content(before),content(after))
        old_plants=json.loads(FIXTURE['files']['BirdingCompanion/Resources/NatureElements.json'])
        new_plants=json.loads((self.package / 'BirdingCompanion/Resources/NatureElements.json').read_text())
        self.assertEqual(new_plants[:80],old_plants);self.assertEqual(len(new_plants),105)
        self.assertEqual(sum(len(p['relations']) for p in new_plants),298)
        ids=set(FIXTURE['birdIDs'])
        for p in new_plants:
            self.assertTrue({r['speciesID'] for r in p['relations']} <= ids)
        previous=json.loads(FIXTURE['files']['BirdingCompanion/Resources/NatureArtworkProvenance.json'])
        current=json.loads((self.package / 'BirdingCompanion/Resources/NatureArtworkProvenance.json').read_text())
        self.assertEqual(current[:len(previous)],previous)
    def test_originals_alpha_atlas_separation_and_provenance(self):
        records=json.loads((self.package / 'Docs/FEEDBACK_V10_ARTWORK.json').read_text())
        self.assertEqual(len(records),13)
        for record in records:
            path=self.package/record['file']
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),record['sha256'])
            image=Image.open(path);self.assertEqual(image.mode,'RGBA');a=image.getchannel('A')
            self.assertEqual(a.getextrema()[0],0)
            if 'atlas' not in record['asset']:
                self.assertFalse(record['anatomyReview']['independentReview']);self.assertFalse(record['ownerApproval']);self.assertEqual(record['anatomyReview']['sha256'],record['sha256']);continue
            self.assertFalse(record['independentBotanicalReview'])
            w,h=image.width//3,image.height//2
            for cell in range(6):
                x,y=cell%3*w,cell//3*h
                edges=[a.getpixel((xx,yy)) for xx in [x,x+w-1] for yy in range(y,y+h)]
                edges += [a.getpixel((xx,yy)) for yy in [y,y+h-1] for xx in range(x,x+w)]
                self.assertLessEqual(max(edges),8,(record['asset'],cell))
    def test_changed_download_payload_aborts_before_modifying_project(self):
        project = self.fixture()
        path = self.package / 'BirdingCompanion/Resources/NatureElements.json'; blob = path.read_bytes()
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
                self.assertEqual(self.updater.apply(project), 28)
                self.assertEqual(self.updater.apply(project), 0)
                if blob is None: self.assertFalse(path.exists())
                else: self.assertEqual(path.read_bytes(), blob)
    def test_existing_original_v6_tests_are_kept(self):
        project = self.fixture()
        path = project / 'Tests/Phase1Tests.swift'
        original = path.read_bytes()
        self.assertEqual(self.updater.apply(project), 28)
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
            if writes == 3: raise RuntimeError('interrupted')
        with self.assertRaises(RuntimeError): self.updater.apply(project, after_write=interrupt)
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual((project / 'BirdingCompanion/Features/Nature/NatureViews.swift').read_text(),
                         FIXTURE['files']['BirdingCompanion/Features/Nature/NatureViews.swift'])

    def test_all_new_media_and_legacy_fallback_are_bound_to_plan(self):
        plants=json.loads((self.package/'BirdingCompanion/Resources/NatureElements.json').read_text())
        for plant in plants[80:]:
            stem='BirdingCompanion/Resources/Assets.xcassets/'+plant['artworkAtlas']+'.imageset/'
            self.assertIn(stem+'illustration.png',self.plan['files']);self.assertIn(stem+'Contents.json',self.plan['files'])
        self.assertTrue(all(not p.startswith('Tests/') for p in self.plan['files']))
    def test_non_app_payload_is_rejected_before_writing(self):
        project = self.fixture()
        plan_path = self.package / 'Docs/FeedbackV10UpdateFiles20261230.json'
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
