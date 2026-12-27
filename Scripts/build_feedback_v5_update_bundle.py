"""Build the offline v5 update from its exact hash-bound payload."""
from pathlib import Path
import hashlib, json, os, zipfile

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'Scripts/Birder-Feedback-v5-update-20261227.zip'
PREFIX = 'Birder-Feedback-v5-update/'
PLAN = ROOT / 'Docs/FeedbackV5UpdateFiles20261227.json'

def build():
    plan = json.loads(PLAN.read_text())
    payload = list(plan['files'])
    extra = [
        'Docs/FeedbackV5UpdateFiles20261227.json',
        'Docs/FEEDBACK_V5_20261227.md',
        'Docs/FeedbackV5Preview.html',
        'Scripts/install_feedback_v5_update.py',
        'Scripts/nature_v4_update_project.py',
        'Scripts/nature_update_project.py',
        'Scripts/field_update_project.py',
        'Scripts/Installeer-Feedback-v5.command'
    ]
    for rel, row in plan['files'].items():
        if hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() != row['sha256']:
            raise ValueError('Payload wijkt af: ' + rel)
    def info(name, executable=False):
        result = zipfile.ZipInfo(PREFIX + name, (2026, 12, 27, 0, 0, 0))
        result.create_system = 3
        result.external_attr = (0o100755 if executable else 0o100644) << 16
        return result
    build_info = dict(sourceCommit=os.getenv('GITHUB_SHA'),
                      verificationURL=('https://github.com/ezralathouwers/Bird/actions/runs/' + os.environ['GITHUB_RUN_ID']) if os.getenv('GITHUB_RUN_ID') else None)
    with zipfile.ZipFile(TARGET, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for rel in payload + extra:
            archive.writestr(info(rel, rel.endswith('.command')), (ROOT / rel).read_bytes(),
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
        archive.writestr(info('LEESMIJ.txt'), (ROOT / 'Docs/FEEDBACK_V5_20261227.md').read_bytes(),
                         compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
        archive.writestr(info('Docs/FeedbackV5Build.json'), json.dumps(build_info, indent=2) + '\n',
                         compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
    with zipfile.ZipFile(TARGET) as archive:
        assert archive.testzip() is None
    metadata = dict(file=str(TARGET.relative_to(ROOT)), bytes=TARGET.stat().st_size,
                    sha256=hashlib.sha256(TARGET.read_bytes()).hexdigest(), payloadFiles=len(payload), **build_info)
    (ROOT / 'Docs/FeedbackV5Package20261227.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print(json.dumps(metadata, indent=2))

if __name__ == '__main__':
    build()
