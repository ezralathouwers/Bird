#!/usr/bin/env python3
"""Build a small offline importer; reuse the already delivered PNG/ZIP series."""
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SERIES = [
    ('CHAT_ILLUSTRATIONS_20261201.json', 'Birder-30-volgende-vogels-20261201.zip'),
    ('CHAT_ILLUSTRATIONS_20261201_EXTRA.json', 'Birder-extra-30-vogels-20261201.zip'),
    ('CHAT_ILLUSTRATIONS_20261201_EXTRA2.json', 'Birder-extra2-30-vogels-20261201.zip'),
] + [(f'CHAT_ILLUSTRATIONS_20261201_EXTRA{i-1}.json', f'Birder-reeks-{i}-20261201.zip')
     for i in range(4, 10)]


def build():
    rows = []
    links = []
    for i, (metadata, archive) in enumerate(SERIES, 1):
        images = json.loads((ROOT / 'Docs' / metadata).read_text())['images']
        rows.extend(dict(r, series=i) for r in images)
        links.append(f'<li><a href="https://raw.githubusercontent.com/ezralathouwers/Bird/61fcf58/Scripts/{archive}">Reeks {i} — {len(images)} beelden</a></li>')
    assert len(rows) == 360
    assert len({(r['speciesID'], r['role']) for r in rows}) == 360
    assert len({r['speciesID'] for r in rows}) == 180
    inventory = dict(format='birder-all-chat-series-v1', images=rows,
                     authorization='Owner requested importing all new birds/all series on 2026-12-02',
                     independentAnatomyReview=False, policy='Add missing roles only; preserve existing destination assets')
    index = ROOT / 'Docs/CHAT_SERIES_IMPORT_20261202.json'
    index.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + '\n')
    target = ROOT / 'Scripts/Birder-alle-nieuwe-vogels-import.zip'
    prefix = 'Birder-alle-nieuwe-vogels-import/'
    download = ('<!doctype html><meta charset="utf-8"><title>Birder — alle reeksen</title>'
                '<style>body{font:18px system-ui;max-width:800px;margin:40px auto;padding:20px;background:#f4f1e8;color:#4c4a44}li{margin:14px 0}</style>'
                '<h1>Alle negen reeksen</h1><p>Download ontbrekende of verouderde pakketten via deze links. '
                'Bewaar alle ZIPs of uitgepakte reeksen in één map. De importer kiest uitsluitend de nieuwste, gecontroleerde PNG-versies. '
                'Ook reeks 6 moet de volledige versie met 30 beelden zijn. GitHub kan vragen om aan te melden.</p><ol>'
                + ''.join(links) + '</ol>')
    readme = ('180 nieuwe vogels toevoegen: alle negen reeksen, 360 illustraties.\n\n'
              '1. Bewaar alle negen ZIPs of uitgepakte reeksen samen in één map.\n'
              '   Open Download-alle-reeksen.html voor de nieuwste downloads als er nog iets ontbreekt.\n'
              '2. Open Scripts/Installeer-alle-nieuwe-vogels.command en kies optie 1.\n'
              '3. Selecteer je huidige app-projectmap met BirdingCompanion.xcodeproj.\n'
              '4. Selecteer de map met alle reeksen (bijvoorbeeld Downloads).\n'
              '5. Open hetzelfde project in Xcode en installeer de app opnieuw op je iPhone.\n\n'
              'Je hoeft geen mappen zoals PrivateBirdLifeRanges te kopiëren. Appgegevens, kaarten, signing en broncode blijven behouden.\n'
              'Bestaande illustraties worden niet vervangen, ook geen oudere of onvolledige lokale versies. Afwijkingen worden vermeld.\n'
              'De eerdere 40 beelden van 30 november zaten al in de app en behoren niet tot deze negen reeksen.\n'
              'Ontbrekende/gewijzigde bestanden stoppen de import vóór installatie. Correcties aan dwergspecht, schaarbek en Akiapolaau '
              'zitten in de nieuwste reeksen 1–3. Alleen de geregistreerde hashes worden geïmporteerd.\n'
              'Geen beeldgeneratie, API-sleutel of automatische downloads. Alleen de eerste start kan Pillow installeren voor controle.\n'
              'Tijdens installatie wordt een manifestherstelkopie gemaakt in .artwork-api/repair-import-backups. '
              'Bij een onderbroken import: optie 2, daarna opnieuw optie 1. Nogmaals uitvoeren bewaart reeds bestaande beelden.\n'
              'De opdracht om alle reeksen te installeren geldt als bulkacceptatie; individuele anatomie-/expertcontrole wordt niet geclaimd.\n')
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
        for name in ['import_all_chat_series.py', 'Installeer-alle-nieuwe-vogels.command',
                     'restore_previous_artwork.py', 'local_artwork_import.py',
                     'artwork_api_repairs.py', 'artwork_api_pilot.py', 'install_artwork_batch.py']:
            z.write(ROOT / 'Scripts' / name, prefix + 'Scripts/' + name)
        z.write(index, prefix + 'Docs/' + index.name)
        z.writestr(prefix + 'Download-alle-reeksen.html', download)
        z.writestr(prefix + 'LEESMIJ.txt', readme)
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
    print(target)


if __name__ == '__main__':
    build()
