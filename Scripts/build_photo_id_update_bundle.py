#!/usr/bin/env python3
"""Package the existing-project source update; no user photos or model weights."""
from pathlib import Path
import zipfile
import build_field_update_bundle as field

ROOT = Path(__file__).resolve().parents[1]


def build():
    field.build()
    target = ROOT / 'Scripts/Birder-FotoID-update-20261130.zip'
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as output:
        with zipfile.ZipFile(ROOT / 'Scripts/Birder-Veldupdate-20261126.zip') as source:
            for old in source.infolist():
                if old.filename.endswith('/LEESMIJ.txt'): continue
                info = zipfile.ZipInfo(old.filename.replace('Birder-Veldupdate/', 'Birder-FotoID-update/', 1))
                info.external_attr = old.external_attr
                info.compress_type = zipfile.ZIP_DEFLATED
                output.writestr(info, source.read(old))
        output.write(ROOT / 'Docs/PHOTO_ID_UPDATE_20261130.md', 'Birder-FotoID-update/Docs/PHOTO_ID_UPDATE_20261130.md')
        output.writestr('Birder-FotoID-update/LEESMIJ.txt', (ROOT / 'Docs/PHOTO_ID_UPDATE_20261130.md').read_text())
    print(target.name)


if __name__ == '__main__': build()
