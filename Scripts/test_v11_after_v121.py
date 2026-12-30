"""Verify the original v11 installer on v10 nature/logbook plus working v12.1 recaps."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Scripts'))
from recaps_update_project import update_project
from test_feedback_v11_update import FeedbackV11Tests

def run():
    FeedbackV11Tests.setUpClass()
    case=FeedbackV11Tests('test_install_idempotency_owner_records_signing_maps_and_previous_art')
    try:
        project=case.fixture()
        v12=json.loads((ROOT/'Docs/RecapsV12UpdateFiles20261230.json').read_text())
        v121=json.loads((ROOT/'Docs/RecapsV121FixFiles20261230.json').read_text())
        for rel in v12['files']:
            path=project/rel;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes((ROOT/rel).read_bytes())
        model='BirdingCompanion/Features/Recaps/RecapModels.swift'
        assert hashlib.sha256((project/model).read_bytes()).hexdigest()==v121['files'][model]['sha256']
        pbx=project/'BirdingCompanion.xcodeproj/project.pbxproj'
        pbx.write_text(update_project(pbx.read_text()))
        v11=case.plan
        assert not set(v11['files']).intersection(v12['files'])
        preserved={p:p.read_bytes() for p in project.rglob('*') if p.is_file() and str(p.relative_to(project)) not in v11['files']}
        installed=case.updater.apply(project)
        assert installed==113,installed
        assert case.updater.apply(project)==0
        for path,blob in preserved.items():assert path.read_bytes()==blob,path
        for rel,row in v11['files'].items():assert hashlib.sha256((project/rel).read_bytes()).hexdigest()==row['sha256'],rel
        plants=json.loads((project/'BirdingCompanion/Resources/NatureElements.json').read_text())
        assert len(plants)==130
        assert sum(len(row['relations']) for row in plants)==349
        assert 'wingspanAscending' in (project/'BirdingCompanion/Features/Logbook/LogbookModels.swift').read_text()
        assert 'selectingWingspan' in (project/'BirdingCompanion/Features/Logbook/LogbookView.swift').read_text()
        print('Original v11 installer applied after v12.1: 113 exact files, 130 plants, 349 links, wingspan sort; second install 0 files; all recap sources, Xcode project/signing, owner records, previous artwork and private maps preserved.')
    finally:
        case.doCleanups();FeedbackV11Tests.tearDownClass()
if __name__=='__main__':run()
