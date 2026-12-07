#!/usr/bin/env python3
"""Import all nine chat illustration series offline, preserving destination artwork."""
import argparse
import datetime
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

from PIL import Image
import local_artwork_import as local
import artwork_api_repairs as transactions
import restore_previous_artwork as carryover

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / 'Docs/CHAT_SERIES_IMPORT_20261202.json'
MAX_PNG_BYTES = 32 * 1024 * 1024


def inventory():
    data = json.loads(INVENTORY.read_text(encoding='utf-8'))
    rows = data['images']
    if len(rows) != 360 or len({(r['speciesID'], r['role']) for r in rows}) != 360:
        raise ValueError('Het installatiepakket moet exact 360 unieke beelden bevatten.')
    for r in rows:
        name = r['speciesID'].replace(':', '-') + '-' + r['role'] + '.png'
        if (not re.fullmatch(r'birdnet-v3:BN[0-9]{5}', r['speciesID'])
                or r['role'] not in ('primary', 'dynamic') or r['file'] != name
                or not re.fullmatch(r'[0-9a-f]{64}', r['sha256'])):
            raise ValueError('Ongeldige registratie in installatiepakket.')
    return rows


def source_index(source, rows):
    """Index loose PNGs and ZIP members without extracting arbitrary paths."""
    source = Path(source).resolve()
    if not source.is_dir():
        raise ValueError('Kies de map met je gedownloade reeksen.')
    wanted = {r['file'] for r in rows}
    found = {name: [] for name in wanted}
    ignored = {'.git', '.artwork-api', 'node_modules', '__MACOSX', 'Library',
               'build', 'DerivedData', '.illustration-import-venv', 'Assets.xcassets'}
    for base, dirs, files in os.walk(source, followlinks=False):
        base = Path(base)
        depth = len(base.relative_to(source).parts)
        dirs[:] = sorted(d for d in dirs if not d.startswith('.') and d not in ignored
                         and not (base / d).is_symlink()) if depth < 5 else []
        for name in sorted(files):
            p = base / name
            if p.is_symlink():
                continue
            if name in wanted:
                found[name].append((p, None))
            elif p.suffix.lower() == '.zip':
                try:
                    with zipfile.ZipFile(p) as z:
                        for item in z.infolist():
                            leaf = Path(item.filename).name
                            if leaf in wanted and not item.is_dir() and item.file_size <= MAX_PNG_BYTES:
                                found[leaf].append((p, item.filename))
                except (OSError, zipfile.BadZipFile):
                    continue
    return found


def image_bytes(reference):
    path, member = reference
    if member is None:
        if path.stat().st_size > MAX_PNG_BYTES:
            raise ValueError('PNG-bestand is te groot.')
        return path.read_bytes()
    with zipfile.ZipFile(path) as z:
        with z.open(member) as handle:
            data = handle.read(MAX_PNG_BYTES + 1)
        if len(data) > MAX_PNG_BYTES:
            raise ValueError('PNG-bestand is te groot.')
        return data


def verify_image(data, row):
    if hashlib.sha256(data).hexdigest() != row['sha256']:
        return False
    with Image.open(io.BytesIO(data)) as im:
        im.load()
        if (im.format != 'PNG' or im.mode != 'RGBA' or min(im.size) < 1024
                or im.size != (row['width'], row['height'])
                or im.getchannel('A').getextrema()[0] != 0):
            raise ValueError('Afmetingen/transparantie ongeldig: ' + row['file'])
    return True


def locate(source, rows):
    found = source_index(source, rows)
    selected, missing = {}, []
    for i, row in enumerate(rows, 1):
        for ref in found[row['file']]:
            try:
                if verify_image(image_bytes(ref), row):
                    selected[row['file']] = ref
                    break
            except (OSError, ValueError, zipfile.BadZipFile, RuntimeError):
                continue
        if row['file'] not in selected:
            missing.append(f"{row['dutchName']} ({row['role']}, reeks {row['series']})")
        if i % 30 == 0:
            print(f'{i}/{len(rows)} beelden gecontroleerd…', flush=True)
    if missing:
        raise ValueError('Ontbrekende of oudere/gewijzigde bestanden; niets geïnstalleerd:\n - '
                         + '\n - '.join(missing)
                         + '\nGebruik de nieuwste ZIPs uit Download-alle-reeksen.html in één map.')
    return selected


def manifest_row(row):
    sha = row['sha256']
    return dict(speciesID=row['speciesID'], asset=Path(row['file']).stem,
                view=row['role'], version=1, sha256=sha, sourceFile=row['file'],
                source='Original illustration generated directly in ChatGPT',
                created='2026-12-01', sourceFacing='right', displayFacing='right',
                displayTransform='none', mediaType='illustration',
                composition='bird-only' if row['role'] == 'primary' else 'habitat-vignette',
                pixelWidth=row['width'], pixelHeight=row['height'],
                ownerAcceptance=dict(method='bulk-user-accepted-unreviewed', sha256=sha,
                                     date='2026-12-02', request='Import all nine new chat series'),
                anatomyReview=dict(sha256=sha, twoWings=False, singleHeadAndBill=False,
                                   poseAndFraming=False, noProps=False),
                visualReview=dict(speciesPlumage=False, styleMatch=False, transparency=False),
                reviewStatus='Owner requested bulk installation; individual expert review pending')


def install(project, source, rows=None, after_swap=None, record_factory=None):
    rows = inventory() if rows is None else rows
    project = Path(project).resolve()
    res = local.resources(project)
    catalog = {r['id'] for r in json.loads((res / 'WorldSpeciesCatalog.json').read_text())}
    unknown = {r['speciesID'] for r in rows} - catalog
    if unknown:
        raise ValueError('Deze projectversie mist soort-IDs: ' + ', '.join(sorted(unknown)))
    selected = locate(source, rows)  # All source checks precede any destination mutation.
    bytes_needed = 0
    for path, member in selected.values():
        if member is None:
            bytes_needed += path.stat().st_size
        else:
            with zipfile.ZipFile(path) as z:
                bytes_needed += z.getinfo(member).file_size
    required = bytes_needed * 2 + 16 * 1024 * 1024
    if shutil.disk_usage(project).free < required:
        raise ValueError(f'Te weinig vrije schijfruimte; er is {required / 1024**3:.2f} GB nodig op je Mac.')
    # Reuse the established locked, staged additive transaction and rollback journal.
    with tempfile.TemporaryDirectory(prefix='birder-chat-payload-', dir=project) as temp:
        payload = Path(temp)
        records = []
        for row in rows:
            data = image_bytes(selected[row['file']])
            if not verify_image(data, row):
                raise ValueError('Bron veranderde tijdens controle: ' + row['file'])
            record = (record_factory or manifest_row)(row)
            folder = payload / 'Assets.xcassets' / (record['asset'] + '.imageset')
            folder.mkdir(parents=True)
            (folder / row['file']).write_bytes(data)
            (folder / 'Contents.json').write_text(json.dumps(dict(
                images=[dict(filename=row['file'], idiom='universal')],
                info=dict(author='xcode', version=1))) + '\n')
            records.append(record)
        (payload / 'ArtworkManifest.json').write_text(json.dumps(records) + '\n')
        return carryover.restore_resources(payload, project, after_swap=after_swap)


def recover(project):
    local.resources(project)
    (project / '.artwork-api').mkdir(exist_ok=True)
    with (project / '.artwork-api/local-import.lock').open('a') as lock, transactions.project_lock(project) as journal:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        transactions.recover(project, journal)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project', type=Path)
    p.add_argument('--source', type=Path)
    p.add_argument('--check-only', action='store_true')
    p.add_argument('--recover', action='store_true')
    args = p.parse_args()
    rows = inventory()
    if args.check_only:
        source = args.source or local.choose('Kies de map met alle negen reeksen (ZIP of uitgepakt).')
        locate(source, rows)
        print('Alle 360 beelden van de 180 soorten zijn compleet en ongewijzigd. Niets geïnstalleerd.')
        return
    project = (args.project or local.choose('Kies je huidige app-projectmap met BirdingCompanion.xcodeproj.')).resolve()
    local.resources(project)
    if args.recover:
        recover(project)
        print('Onderbroken import teruggedraaid. Start opnieuw met optie 1.')
        return
    source = args.source or local.choose('Kies de map met alle negen reeksen (ZIP of uitgepakt).')
    result = install(project, source, rows)
    print(f"Klaar: {result['restored']} illustraties toegevoegd; {result['kept']} bestaande beelden behouden.")
    if result['warnings']:
        print('Deze bestaande, afwijkende/onvolledige beelden zijn behouden:')
        for w in result['warnings']:
            print(' - ' + w['asset'])
    print('Open ditzelfde project in Xcode en installeer het opnieuw op je iPhone.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, subprocess.CalledProcessError) as error:
        raise SystemExit('Import gestopt: ' + str(error))
