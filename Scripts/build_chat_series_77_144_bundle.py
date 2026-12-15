#!/usr/bin/env python3
"""Freeze the 68 published downloads, including only completed images of 144."""
import html
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
INVENTORY_NAME = 'CHAT_SERIES_IMPORT_77_144_20261215.json'
INCLUDE = ['import_chat_series_77_144.py', 'Installeer-reeksen-77-144.command',
           'import_all_chat_series.py', 'restore_previous_artwork.py', 'local_artwork_import.py',
           'artwork_api_repairs.py', 'artwork_api_pilot.py', 'install_artwork_batch.py']


def build():
    index = (ROOT / 'Docs/CHAT_ILLUSTRATIONS_DOWNLOADS_77_144.md').read_text()
    urls = re.findall(r'https://github.com/ezralathouwers/Bird/raw/[a-f0-9]+/Scripts/'
                      r'Birder-reeks-\d+(?:-deel1)?-\d+\.zip', index)
    assert len(urls) == 68
    rows, downloads = [], []
    for url in urls:
        filename = url.rsplit('/', 1)[1]
        series, date = re.fullmatch(r'Birder-reeks-(\d+)(?:-deel1)?-(\d+)\.zip', filename).groups()
        series = int(series)
        with zipfile.ZipFile(ROOT / 'Scripts' / filename) as z:
            manifests = [n for n in z.namelist() if n.endswith('/bestanden.json')]
            assert len(manifests) == 1, filename
            images = json.loads(z.read(manifests[0]))
        assert len(images) == (2 if series == 144 else 18 if series == 100 else 20)
        rows.extend(dict(r, series=series, created=f'{date[:4]}-{date[4:6]}-{date[6:]}',
                         sourceArchive=filename, downloadURL=url) for r in images)
        downloads.append(dict(series=series, images=len(images), url=url, archive=filename))
    assert {d['series'] for d in downloads} == set(range(77, 145))
    assert len(rows) == len({(r['speciesID'], r['role']) for r in rows}) == 1340
    assert len({r['speciesID'] for r in rows}) == 670
    # Keep candidate review flags from their source; acceptance is recorded only
    # in the destination manifest when the user runs the requested installation.
    data = dict(format='birder-chat-series-77-144-v1', images=rows, downloads=downloads,
                authorization='Owner requested installer for delivered series 77–144 on 2026-12-15',
                independentAnatomyReview=False, partialSeries=dict(series=144, includedImages=2, pendingImages=18),
                policy='Add missing roles only; preserve existing destination assets')
    inventory = ROOT / 'Docs' / INVENTORY_NAME
    inventory.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    (ROOT / 'Scripts/Installeer-reeksen-77-144.command').chmod(0o755)
    prefix = 'Birder-illustraties-reeksen-77-144-import/'
    target = ROOT / 'Scripts/Birder-illustraties-reeksen-77-144-import.zip'
    table = ''.join(f'<tr><td>{d["series"]}</td><td>{d["images"]}</td><td>'
                    f'<a href="{html.escape(d["url"])}">ZIP downloaden</a></td></tr>' for d in downloads)
    download_page = ('<!doctype html><html lang="nl"><meta charset="utf-8">'
                     '<meta name="viewport" content="width=device-width,initial-scale=1">'
                     '<title>Birder — reeksen 77–144 downloaden</title>'
                     '<style>body{font:17px system-ui;background:#f4f1e8;color:#4c4a44;'
                     'max-width:850px;margin:30px auto;padding:0 20px}td,th{padding:10px 24px;'
                     'border-bottom:1px solid #d5cfc4;text-align:left}a{color:#606942}</style>'
                     '<h1>Reeksen 77–144</h1><p>68 ZIPs, 1340 beelden. '
                     'Gebruik de volledige versies van 80, 101 en 108. '
                     'Reeks 144 bevat voorlopig 2 beelden van de bruinkraaggierzwaluw. '
                     'Bij deze privérepository kan aanmelden op GitHub nodig zijn.</p>'
                     '<table><tr><th>Reeks</th><th>Beelden</th><th>Download</th></tr>'+table+'</table></html>')
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
        for name in INCLUDE:
            z.write(ROOT / 'Scripts' / name, prefix + 'Scripts/' + name)
        z.write(inventory, prefix + 'Docs/' + inventory.name)
        z.writestr(prefix + 'LEESMIJ.txt', (ROOT / 'Docs/CHAT_SERIES_IMPORT_77_144_20261215.md').read_text())
        z.writestr(prefix + 'Download-reeksen-77-144.html', download_page)
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        assert len(z.namelist()) == len(INCLUDE) + 3
    print(target.name, len(rows), 'beelden voor 670 soorten;', target.stat().st_size, 'bytes')


if __name__ == '__main__':
    build()
