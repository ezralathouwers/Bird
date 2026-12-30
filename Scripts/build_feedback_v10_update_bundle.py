"""Build the offline v10 update from its exact hash-bound payload."""
from pathlib import Path
import hashlib, json, os, zipfile

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'Scripts/Birder-Feedback-v10-update-20261230.zip'
PREFIX = 'Birder-Feedback-v10-update/'
PLAN = ROOT / 'Docs/FeedbackV10UpdateFiles20261230.json'

def build():
    plan = json.loads(PLAN.read_text())
    payload = list(plan['files'])
    extra = [
        'Docs/FeedbackV10UpdateFiles20261230.json',
        'Docs/FEEDBACK_V10_20261230.md',
        'Docs/FeedbackV10Preview.html',
        'Docs/FEEDBACK_V10_ARTWORK.json',
        'Docs/NatureFoodCoverage20261229.json',
        'Docs/NaturePlantExpansionV10_20261230.json',
        'Docs/Data/EltonTraits/README.md',
        'Scripts/install_feedback_v10_update.py',
        'Scripts/nature_v4_update_project.py',
        'Scripts/nature_update_project.py',
        'Scripts/field_update_project.py',
        'Scripts/Installeer-Feedback-v10.command'
    ]
    for rel, row in plan['files'].items():
        if hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() != row['sha256']:
            raise ValueError('Payload wijkt af: ' + rel)
    def info(name, executable=False):
        result = zipfile.ZipInfo(PREFIX + name, (2026, 12, 30, 0, 0, 0))
        result.create_system = 3
        result.external_attr = (0o100755 if executable else 0o100644) << 16
        return result
    build_info = dict(sourceCommit=os.getenv('GITHUB_SHA'),
                      verificationURL=('https://github.com/ezralathouwers/Bird/actions/runs/' + os.environ['GITHUB_RUN_ID']) if os.getenv('GITHUB_RUN_ID') else None)
    with zipfile.ZipFile(TARGET, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for rel in payload + extra:
            archive.writestr(info(rel, rel.endswith('.command')), (ROOT / rel).read_bytes(),
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
        archive.writestr(info('LEESMIJ.txt'), (ROOT / 'Docs/FEEDBACK_V10_20261230.md').read_bytes(),
                         compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
        archive.writestr(info('Docs/FeedbackV10Build.json'), json.dumps(build_info, indent=2) + '\n',
                         compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
    with zipfile.ZipFile(TARGET) as archive:
        assert archive.testzip() is None
    metadata = dict(file=str(TARGET.relative_to(ROOT)), bytes=TARGET.stat().st_size,
                    sha256=hashlib.sha256(TARGET.read_bytes()).hexdigest(), payloadFiles=len(payload), **build_info)
    (ROOT / 'Docs/FeedbackV10Package20261230.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print(json.dumps(metadata, indent=2))

if __name__ == '__main__':
    build()
