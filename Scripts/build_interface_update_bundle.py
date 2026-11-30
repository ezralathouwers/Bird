#!/usr/bin/env python3
"""Ship the photo/location/session UI follow-up without copying local resources."""
from pathlib import Path
import zipfile
import build_field_update_bundle as field

ROOT = Path(__file__).resolve().parents[1]


def build():
    field.build()
    target = ROOT / 'Scripts/Birder-Interface-update-20261130.zip'
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as output:
        with zipfile.ZipFile(ROOT / 'Scripts/Birder-Veldupdate-20261126.zip') as source:
            for old in source.infolist():
                if old.filename.endswith('/LEESMIJ.txt'): continue
                info = zipfile.ZipInfo(old.filename.replace('Birder-Veldupdate/', 'Birder-Interface-update/', 1))
                info.external_attr = old.external_attr
                info.compress_type = zipfile.ZIP_DEFLATED
                output.writestr(info, source.read(old))
        output.write(ROOT / 'Docs/INTERFACE_UPDATE_20261130.md', 'Birder-Interface-update/Docs/INTERFACE_UPDATE_20261130.md')
        output.writestr('Birder-Interface-update/LEESMIJ.txt', (ROOT / 'Docs/INTERFACE_UPDATE_20261130.md').read_text())
    print(target.name)


if __name__ == '__main__': build()
