"""Verify v9 catalog -> v10 -> v11 while keeping working v12.1 recaps."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Scripts'))
from recaps_update_project import update_project
from test_feedback_v10_update import FeedbackV10Tests
from test_feedback_v11_update import FeedbackV11Tests

def run():
    FeedbackV10Tests.setUpClass();FeedbackV11Tests.setUpClass()
    case=FeedbackV10Tests('test_install_idempotency_owner_records_signing_maps_and_previous_art')
    try:
        project=case.fixture()
        # The v10 fixture only stores files touched by that update. Restore the
        # unchanged logbook context from the independently frozen v11 baseline.
        baseline=json.loads((ROOT/'Docs/FeedbackV11BaseFixture20261230.json').read_text())
        for rel,text in baseline['files'].items():
            target=project/rel
            if target.exists():continue
            target.parent.mkdir(parents=True,exist_ok=True);target.write_text(text)
        v12=json.loads((ROOT/'Docs/RecapsV12UpdateFiles20261230.json').read_text())
        v121=json.loads((ROOT/'Docs/RecapsV121FixFiles20261230.json').read_text())
        for rel in v12['files']:
            path=project/rel;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes((ROOT/rel).read_bytes())
        model='BirdingCompanion/Features/Recaps/RecapModels.swift'
        assert hashlib.sha256((project/model).read_bytes()).hexdigest()==v121['files'][model]['sha256']
        catalog='BirdingCompanion/Resources/NatureElements.json'
        # Exact SHA-256 of the owner-uploaded catalog, also the published v9 file.
        assert hashlib.sha256((project/catalog).read_bytes()).hexdigest()=='c0a23348e7508f9393bdb857d88be5d9e3a78879f5ffd28cb12ef44a4c6a3258'
        pbx=project/'BirdingCompanion.xcodeproj/project.pbxproj';pbx.write_text(update_project(pbx.read_text()))
        v10=case.plan;v11=FeedbackV11Tests.plan
        changes=set(v10['files'])|set(v11['files'])
        assert not changes.intersection(v12['files'])
        preserved={p:p.read_bytes() for p in project.rglob('*') if p.is_file() and str(p.relative_to(project)) not in changes}
        assert case.updater.apply(project)==28
        assert case.updater.apply(project)==0
        assert len(json.loads((project/catalog).read_text()))==105
        assert FeedbackV11Tests.updater.apply(project)==113
        assert FeedbackV11Tests.updater.apply(project)==0
        for path,blob in preserved.items():assert path.read_bytes()==blob,path
        for rel,row in v11['files'].items():assert hashlib.sha256((project/rel).read_bytes()).hexdigest()==row['sha256'],rel
        plants=json.loads((project/catalog).read_text());assert len(plants)==130
        assert sum(len(row['relations']) for row in plants)==349
        assert 'wingspanAscending' in (project/'BirdingCompanion/Features/Logbook/LogbookModels.swift').read_text()
        assert 'selectingWingspan' in (project/'BirdingCompanion/Features/Logbook/LogbookView.swift').read_text()
        print('Uploaded v9 catalog fixture -> v10 (28 files / 105 plants) -> v11 (113 files / 130 plants / 349 links / wingspan sort). Each installer is idempotent. Recap v12.1 sources, Xcode project/signing, owner records, previous artwork and private maps preserved.')
    finally:
        case.doCleanups();FeedbackV11Tests.tearDownClass();FeedbackV10Tests.tearDownClass()
if __name__=='__main__':run()
