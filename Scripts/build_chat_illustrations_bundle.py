#!/usr/bin/env python3
"""Package the exact owner-accepted originals and offline additive importer."""
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def build():
    approval = json.loads((ROOT / 'Docs/CHAT_ILLUSTRATIONS_20261130.json').read_text())
    expected = {(r['speciesID'], r['role']) for r in approval['images']}
    res = ROOT / 'BirdingCompanion/Resources'
    manifest = [r for r in json.loads((res / 'ArtworkManifest.json').read_text())
                if (r['speciesID'], r['view']) in expected]
    assert len(manifest) == len(expected) == 40
    prefix = 'Birder-20-nieuwe-vogels-import/'
    target = ROOT / 'Scripts/Birder-20-nieuwe-vogels-import.zip'
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
        for relative in ['Scripts/import_chat_illustrations.py', 'Scripts/Installeer-20-nieuwe-vogels.command',
                         'Scripts/restore_previous_artwork.py', 'Scripts/local_artwork_import.py',
                         'Scripts/artwork_api_repairs.py', 'Scripts/artwork_api_pilot.py',
                         'Scripts/install_artwork_batch.py', 'Docs/CHAT_ILLUSTRATIONS_20261130.json']:
            z.write(ROOT / relative, prefix + relative)
        z.writestr(prefix + 'Illustraties/ArtworkManifest.json', json.dumps(manifest, ensure_ascii=False, indent=2)+'\n')
        for row in manifest:
            folder = res / 'Assets.xcassets' / (row['asset'] + '.imageset')
            for path in folder.iterdir():
                z.write(path, prefix + 'Illustraties/Assets.xcassets/' + folder.name + '/' + path.name)
        z.writestr(prefix + 'LEESMIJ.txt', '40 goedgekeurde illustraties toevoegen aan je huidige Birder-project.\n\n1. Pak de ZIP uit.\n2. Open Scripts/Installeer-20-nieuwe-vogels.command.\n3. Kies optie 1 en selecteer je huidige app-projectmap met BirdingCompanion.xcodeproj.\n4. Open datzelfde project in Xcode en installeer opnieuw op je iPhone.\n\nBestaande beelden worden behouden. Je hoeft geen mappen te kopiëren.\nGeen API-sleutel of beeldgeneratie. Alleen bij de eerste start kan Pillow worden geïnstalleerd voor bestandscontrole.\nEen manifestherstelkopie wordt in .artwork-api/repair-import-backups bewaard.\nBij een onderbroken import: start opnieuw en kies optie 2, daarna optie 1.\nJe goedkeuring is vastgelegd; er wordt geen afzonderlijke anatomie-/expertkeuring geclaimd.\n')
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        assert sum(name.endswith('.png') for name in z.namelist()) == 40
    print(target)
    return target


if __name__ == '__main__': build()
