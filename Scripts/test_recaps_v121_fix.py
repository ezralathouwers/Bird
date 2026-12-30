"""Install the exact v12.1 ZIP into isolated v12 projects and check recovery."""
from pathlib import Path
import ast,hashlib,importlib.util,json,subprocess,sys,tempfile,unittest,zipfile
ROOT=Path(__file__).resolve().parents[1]
ZIP=ROOT/'Scripts/Birder-Overzichten-v12.1-herstel-20261230.zip'
FIXTURE=json.loads((ROOT/'Docs/RecapsV121BaseFixture20261230.json').read_text())
PREFIX='Birder-Overzichten-v12.1-herstel'
MODEL='BirdingCompanion/Features/Recaps/RecapModels.swift'
class RecapFixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        with zipfile.ZipFile(ZIP) as archive:archive.extractall(cls.temp.name)
        cls.package=Path(cls.temp.name)/PREFIX
        cls.plan=json.loads((cls.package/'Docs/RecapsV121FixFiles20261230.json').read_text())
        spec=importlib.util.spec_from_file_location('recaps_fix_installer',cls.package/'Scripts/install_recaps_v121_fix.py')
        cls.installer=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.installer)
    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()
    def fixture(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);project=Path(temp.name)
        for rel,text in FIXTURE['files'].items():
            target=project/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(text)
        pbx=project/'BirdingCompanion.xcodeproj/project.pbxproj'
        pbx.write_text(pbx.read_text().replace('org.example.BirdingCompanion','be.owner.Birder').replace('CODE_SIGN_STYLE = Automatic;','CODE_SIGN_STYLE = Automatic; DEVELOPMENT_TEAM = OWNTEAM;'))
        owners={
            'BirdingCompanion/App/CompanionRootView.swift':b'owner root layout change',
            'BirdingCompanion/Resources/Assets.xcassets/owner-bird.imageset/illustration.png':b'owner artwork',
            'BirdingCompanion/Resources/PrivateBirdLifeRanges/private.bin':b'private map',
            'observations-v1.json':b'{"observations":[],"natureSeen":[]}',
            'Tests/Phase1Tests.swift':b'locally edited tests must not be changed',
        }
        for rel,blob in owners.items():
            target=project/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(blob)
        return project
    def test_exact_package_only_one_app_file_and_executable_launcher(self):
        with zipfile.ZipFile(ZIP) as archive:
            self.assertIsNone(archive.testzip())
            names=[n for n in archive.namelist() if '/BirdingCompanion/' in n]
            self.assertEqual(names,[PREFIX+'/'+MODEL])
            self.assertEqual(set(self.plan['files']),{MODEL})
            self.assertTrue(archive.getinfo(PREFIX+'/Scripts/Installeer-Overzichten-v12.1.command').external_attr>>16 & 0o111)
        for rel,row in self.plan['files'].items():
            self.assertEqual(hashlib.sha256((self.package/rel).read_bytes()).hexdigest(),row['sha256'])
        for path in (self.package/'Scripts').glob('*.py'):ast.parse(path.read_text())
        subprocess.run(['bash','-n',str(self.package/'Scripts/Installeer-Overzichten-v12.1.command')],check=True)
    def test_install_idempotency_and_preserve_every_other_owner_file(self):
        project=self.fixture();before={p:p.read_bytes() for p in project.rglob('*') if p.is_file() and p!=project/MODEL}
        self.assertEqual(self.installer.apply(project),1)
        self.assertEqual(self.installer.apply(project),0)
        self.assertEqual((project/MODEL).read_bytes(),(self.package/MODEL).read_bytes())
        for path,blob in before.items():self.assertEqual(path.read_bytes(),blob,str(path))
    def test_unknown_local_model_aborts(self):
        project=self.fixture();target=project/MODEL;target.write_text('// owner changed this')
        with self.assertRaisesRegex(ValueError,'Onbekende'):self.installer.apply(project)
        self.assertEqual(target.read_text(),'// owner changed this')
    def test_missing_model_aborts(self):
        project=self.fixture();(project/MODEL).unlink()
        with self.assertRaisesRegex(ValueError,'Ontbrekend'):self.installer.apply(project)
        self.assertFalse((project/MODEL).exists())
    def test_project_without_v12_is_rejected(self):
        project=self.fixture();before=(project/MODEL).read_bytes()
        (project/'BirdingCompanion/Features/Recaps/RecapViews.swift').unlink()
        with self.assertRaisesRegex(ValueError,'Overzichten v12'):self.installer.apply(project)
        self.assertEqual((project/MODEL).read_bytes(),before)
    def test_interruption_restores_original_model(self):
        project=self.fixture();before={p:p.read_bytes() for p in project.rglob('*') if p.is_file()}
        def fail():raise RuntimeError('interrupted')
        with self.assertRaisesRegex(RuntimeError,'interrupted'):self.installer.apply(project,after_write=fail)
        for path,blob in before.items():self.assertEqual(path.read_bytes(),blob)
        self.assertFalse((project/'.artwork-api/pending-recaps-v12-1-fix.json').exists())
    def test_pending_v12_update_stops_before_writing(self):
        project=self.fixture();before=(project/MODEL).read_bytes();folder=project/'.artwork-api';folder.mkdir()
        (folder/'pending-recaps-v12-update.json').write_text('{}')
        with self.assertRaisesRegex(ValueError,'onderbroken'):self.installer.apply(project)
        self.assertEqual((project/MODEL).read_bytes(),before)
    def test_payload_tampering_is_rejected(self):
        project=self.fixture();source=self.package/MODEL;original=source.read_bytes()
        try:
            source.write_bytes(original+b'// modified')
            with self.assertRaisesRegex(ValueError,'Downloadbestand gewijzigd'):self.installer.apply(project)
        finally:source.write_bytes(original)
        self.assertEqual((project/MODEL).read_text(),FIXTURE['files'][MODEL])
    def test_destination_symlink_is_rejected(self):
        project=self.fixture()
        with tempfile.TemporaryDirectory() as external:
            target=Path(external)/'external.swift';target.write_text('// external source')
            (project/MODEL).unlink();(project/MODEL).symlink_to(target)
            with self.assertRaisesRegex(ValueError,'Onveilig'):self.installer.apply(project)
            self.assertEqual(target.read_text(),'// external source')
    def test_manual_recovery_refuses_subsequent_edits(self):
        project=self.fixture();saved=self.installer.recover
        def leave_pending(_):raise RuntimeError('process ended before recovery')
        self.installer.recover=leave_pending
        try:
            with self.assertRaisesRegex(RuntimeError,'process ended'):
                self.installer.apply(project,after_write=lambda:(_ for _ in ()).throw(RuntimeError('write interrupted')))
        finally:self.installer.recover=saved
        journal=project/'.artwork-api/pending-recaps-v12-1-fix.json';self.assertTrue(journal.exists())
        target=project/MODEL;good=target.read_bytes();target.write_text('// subsequent edit')
        with self.assertRaisesRegex(ValueError,'nadien gewijzigd'):saved(project)
        self.assertTrue(journal.exists());self.assertEqual(target.read_text(),'// subsequent edit')
        target.write_bytes(good);saved(project)
        self.assertFalse(journal.exists());self.assertEqual(target.read_text(),FIXTURE['files'][MODEL])
if __name__=='__main__':unittest.main()
