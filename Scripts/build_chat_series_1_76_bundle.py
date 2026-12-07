#!/usr/bin/env python3
"""Freeze all delivered primary/dynamic candidates through series 76."""
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def build():
    batches = [('20261130', '', 'eerste 20 vogels')]
    batches += [('20261201', '' if i == 1 else '_EXTRA' if i == 2 else f'_EXTRA{i-1}', i) for i in range(1, 10)]
    batches += [('20261202', '' if i == 10 else '_EXTRA' if i == 11 else f'_EXTRA{i-10}', i) for i in range(10, 14)]
    batches += [('20261203', '', 14), ('20261203', '_EXTRA', 15)]
    batches += [('20261204', '' if i == 16 else '_EXTRA' if i == 17 else f'_EXTRA{i-16}', i) for i in range(16, 43)]
    batches += [('20261205', '' if i == 43 else '_EXTRA' if i == 44 else f'_EXTRA{i-43}', i) for i in range(43, 57)]
    batches += [('20261206', '' if i == 57 else '_EXTRA' if i == 58 else f'_EXTRA{i-57}', i) for i in range(57, 69)]
    batches += [('20261207', '' if i == 69 else f'_EXTRA{i-69}', i) for i in range(69, 77)]
    batches += [('20261202', '_ALAGOAS_CORRECTED', 'Alagoaspauwies-correctie')]
    rows = []
    for day, suffix, series in batches:
        source = f'CHAT_ILLUSTRATIONS_{day}{suffix}.json'
        images = json.loads((ROOT / 'Docs' / source).read_text())['images']
        for row in images:
            rows.append(dict(row, series=series, created=f'{day[:4]}-{day[4:6]}-{day[6:]}', metadata=source))
    assert len(rows) == len({(r['speciesID'], r['role']) for r in rows}) == 1674
    assert len({r['speciesID'] for r in rows}) == 837
    inventory = dict(format='birder-chat-series-through-76-v1', images=rows,
                     authorization='Owner requested installation of all downloaded new illustrations on 2026-12-07',
                     independentAnatomyReview=False, policy='Add missing roles only; preserve existing destination assets')
    path = ROOT / 'Docs/CHAT_SERIES_IMPORT_20261207.json'
    path.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + '\n')
    (ROOT / 'Scripts/Installeer-reeksen-1-76.command').chmod(0o755)
    include = ['import_chat_series_1_76.py', 'Installeer-reeksen-1-76.command',
               'import_all_chat_series.py', 'restore_previous_artwork.py', 'local_artwork_import.py',
               'artwork_api_repairs.py', 'artwork_api_pilot.py', 'install_artwork_batch.py']
    target = ROOT / 'Scripts/Birder-illustraties-reeksen-1-76-import.zip'
    prefix = 'Birder-illustraties-reeksen-1-76-import/'
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
        for name in include:
            z.write(ROOT / 'Scripts' / name, prefix + 'Scripts/' + name)
        z.write(path, prefix + 'Docs/' + path.name)
        z.writestr(prefix + 'LEESMIJ.txt', (ROOT / 'Docs/CHAT_SERIES_IMPORT_20261207.md').read_text())
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
    print(target.name, len(rows), 'beelden voor 837 soorten')


if __name__ == '__main__':
    build()
