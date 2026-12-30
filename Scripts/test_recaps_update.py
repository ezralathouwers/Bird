"""Exercise the exact downloadable recap ZIP against a v11 baseline and owner files."""
from pathlib import Path
import ast,hashlib,importlib.util,json,subprocess,sys,tempfile,unittest,zipfile
ROOT=Path(__file__).resolve().parents[1]
ZIP=ROOT/'Scripts/Birder-Overzichten-v12-update-20261230.zip'
FIXTURE=json.loads((ROOT/'Docs/RecapsBaseFixture20261230.json').read_text())
PREFIX='Birder-Overzichten-v12-update'
class RecapInstallerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        with zipfile.ZipFile(ZIP) as archive:archive.extractall(cls.temp.name)
        cls.package=Path(cls.temp.name)/PREFIX
        cls.plan=json.loads((cls.package/'Docs/RecapsV12UpdateFiles20261230.json').read_text())
        sys.path.insert(0,str(cls.package/'Scripts'))
        spec=importlib.util.spec_from_file_location('recaps_installer',cls.package/'Scripts/install_recaps_v12_update.py')
        cls.installer=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.installer)
    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()
    def fixture(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);project=Path(temp.name)
        for rel,text in FIXTURE['files'].items():
            target=project/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(text)
        pbx=project/'BirdingCompanion.xcodeproj/project.pbxproj'
        pbx.write_text(pbx.read_text().replace('org.example.BirdingCompanion','be.owner.Birder').replace('CODE_SIGN_STYLE = Automatic;','CODE_SIGN_STYLE = Automatic; DEVELOPMENT_TEAM = OWNTEAM;'))
        self.owners={
            'BirdingCompanion/Resources/NatureFoods.json':b'owner v11 foods',
            'BirdingCompanion/Resources/Assets.xcassets/owner-bird.imageset/illustration.png':b'owner artwork',
            'BirdingCompanion/Resources/PrivateBirdLifeRanges/private.bin':b'private map',
            'observations-v1.json':b'{"observations":[],"natureSeen":[]}',
            'Tests/Phase1Tests.swift':b'locally edited tests must not block or be changed',
        }
        for rel,blob in self.owners.items():
            target=project/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(blob)
        return project
    def assertOwners(self,project):
        for rel,blob in self.owners.items():self.assertEqual((project/rel).read_bytes(),blob,rel)
    def test_exact_package_crc_hashes_python_syntax_and_executable_launcher(self):
        with zipfile.ZipFile(ZIP) as archive:
            self.assertIsNone(archive.testzip())
            self.assertFalse(any('/Tests/' in name or name.endswith('.png') for name in archive.namelist()))
            self.assertEqual(len(self.plan['files']),4)
            self.assertTrue(archive.getinfo(PREFIX+'/Scripts/Installeer-Overzichten-v12.command').external_attr>>16 & 0o111)
        for rel,row in self.plan['files'].items():
            self.assertEqual(hashlib.sha256((self.package/rel).read_bytes()).hexdigest(),row['sha256'])
        for path in (self.package/'Scripts').glob('*.py'):ast.parse(path.read_text())
        subprocess.run(['bash','-n',str(self.package/'Scripts/Installeer-Overzichten-v12.command')],check=True)
    def test_install_register_sources_idempotency_and_preserve_owner_data(self):
        project=self.fixture();pbx=project/'BirdingCompanion.xcodeproj/project.pbxproj'
        before=pbx.read_text()
        self.assertEqual(self.installer.apply(project),5)
        self.assertEqual(self.installer.apply(project),0)
        self.assertOwners(project)
        after=pbx.read_text();self.assertIn('be.owner.Birder',after);self.assertIn('DEVELOPMENT_TEAM = OWNTEAM;',after)
        for name in ['RecapModels.swift','RecapViews.swift']:self.assertEqual(after.count(name),1)
        # Only the two added definitions/references differ; signing and private map registrations remain intact.
        from recaps_update_project import update_project
        self.assertEqual(after,update_project(before));self.assertEqual(update_project(after),after)
    def test_unknown_local_app_source_aborts_before_writes(self):
        project=self.fixture();target=project/'BirdingCompanion/App/CompanionRootView.swift';target.write_text('// owner changed this')
        before={str(p.relative_to(project)):p.read_bytes() for p in project.rglob('*') if p.is_file()}
        with self.assertRaisesRegex(ValueError,'Onbekende'):self.installer.apply(project)
        for rel,blob in before.items():self.assertEqual((project/rel).read_bytes(),blob)
        self.assertFalse((project/'BirdingCompanion/Features/Recaps').exists())
    def test_missing_base_source_aborts(self):
        project=self.fixture();(project/'BirdingCompanion/Features/Discover/DiscoverView.swift').unlink()
        with self.assertRaisesRegex(ValueError,'Ontbrekend'):self.installer.apply(project)
        self.assertFalse((project/'BirdingCompanion/Features/Recaps').exists())
    def test_existing_new_source_is_not_silently_overwritten(self):
        project=self.fixture();target=project/'BirdingCompanion/Features/Recaps/RecapModels.swift';target.parent.mkdir();target.write_text('// owner recap')
        with self.assertRaisesRegex(ValueError,'Onbekende'):self.installer.apply(project)
        self.assertEqual(target.read_text(),'// owner recap')
    def test_interruption_restores_code_project_and_removes_new_directories(self):
        project=self.fixture();before={p:p.read_bytes() for p in project.rglob('*') if p.is_file()}
        writes=0
        def fail():
            nonlocal writes
            writes+=1
            if writes==4:raise RuntimeError('interrupted')
        with self.assertRaisesRegex(RuntimeError,'interrupted'):self.installer.apply(project,after_write=fail)
        for path,blob in before.items():self.assertEqual(path.read_bytes(),blob)
        self.assertFalse((project/'BirdingCompanion/Features/Recaps').exists());self.assertOwners(project)
        self.assertEqual(self.installer.apply(project),5)
    def test_pending_other_update_stops(self):
        project=self.fixture();folder=project/'.artwork-api';folder.mkdir();(folder/'pending-feedback-v11-update.json').write_text('{}')
        with self.assertRaisesRegex(ValueError,'onderbroken'):self.installer.apply(project)
        self.assertFalse((project/'BirdingCompanion/Features/Recaps').exists())
    def test_payload_tampering_is_rejected(self):
        project=self.fixture();source=self.package/'BirdingCompanion/Features/Recaps/RecapModels.swift';original=source.read_bytes()
        try:
            source.write_bytes(original+b'// modified')
            with self.assertRaisesRegex(ValueError,'Downloadbestand gewijzigd'):self.installer.apply(project)
        finally:source.write_bytes(original)
        self.assertFalse((project/'BirdingCompanion/Features/Recaps').exists())
    def test_escape_through_destination_symlink_is_rejected(self):
        project=self.fixture()
        with tempfile.TemporaryDirectory() as external:
            (project/'BirdingCompanion/Features/Recaps').symlink_to(external,target_is_directory=True)
            with self.assertRaisesRegex(ValueError,'Onveilig'):self.installer.apply(project)
            self.assertFalse(list(Path(external).iterdir()))
    def test_manual_recovery_checks_all_files_before_rollback(self):
        project=self.fixture();saved=self.installer.recover
        def leave_pending(_):raise RuntimeError('process ended before recovery')
        self.installer.recover=leave_pending
        try:
            with self.assertRaisesRegex(RuntimeError,'process ended'):self.installer.apply(project,after_write=lambda:(_ for _ in ()).throw(RuntimeError('write interrupted')))
        finally:self.installer.recover=saved
        journal=project/'.artwork-api/pending-recaps-v12-update.json';self.assertTrue(journal.exists())
        target=project/'BirdingCompanion/App/CompanionRootView.swift';good=target.read_bytes();target.write_text('// subsequent edit')
        with self.assertRaisesRegex(ValueError,'nadien gewijzigd'):saved(project)
        self.assertTrue(journal.exists())
        target.write_bytes(good);saved(project)
        self.assertFalse(journal.exists())
        self.assertEqual(target.read_text(),FIXTURE['files']['BirdingCompanion/App/CompanionRootView.swift'])
if __name__=='__main__':unittest.main()
