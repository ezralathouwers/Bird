#!/usr/bin/env python3
"""Install the frozen delivered illustration series 77–144, additively."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import zipfile

import import_all_chat_series as base

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / 'Docs/CHAT_SERIES_IMPORT_77_144_20261215.json'
locate = base.locate


def inventory():
    rows = json.loads(INVENTORY.read_text(encoding='utf-8'))['images']
    if len(rows) != 1340 or len({(r['speciesID'], r['role']) for r in rows}) != 1340:
        raise ValueError('Het installatiepakket moet exact 1340 unieke beelden bevatten.')
    counts = {}
    for row in rows:
        if (not re.fullmatch(r'birdnet-v3:BN[0-9]{5}', row['speciesID'])
                or row['role'] not in ('primary', 'dynamic')
                or row['file'] != row['speciesID'].replace(':', '-') + '-' + row['role'] + '.png'
                or not re.fullmatch(r'[0-9a-f]{64}', row['sha256'])
                or not isinstance(row['series'], int) or not 77 <= row['series'] <= 144):
            raise ValueError('Ongeldige registratie in installatiepakket.')
        counts[row['series']] = counts.get(row['series'], 0) + 1
    expected = {n: 2 if n == 144 else 18 if n == 100 else 20 for n in range(77, 145)}
    if counts != expected:
        raise ValueError('Onvolledige selectie: gebruik het volledige installatiepakket.')
    return rows


def manifest_row(row):
    record = base.manifest_row(row)
    record['created'] = row['created']
    record['ownerAcceptance'].update(
        date='2026-12-15', request='Install downloaded illustration series 77–144 (144 part 1 only)')
    record['chatSeries'] = row['series']
    return record


def needed_rows(project, rows):
    res = base.local.resources(project)
    existing = {r['asset'] for r in json.loads((res / 'ArtworkManifest.json').read_text())}
    return [r for r in rows if Path(r['file']).stem not in existing
            and not (res / 'Assets.xcassets' / (Path(r['file']).stem + '.imageset')).exists()]


def install(project, source, rows=None, after_swap=None):
    rows = inventory() if rows is None else rows
    project = Path(project).resolve()
    base.local.resources(project)
    if (project / '.artwork-api/pending-repair-install.json').exists():
        raise ValueError('Onderbroken import gevonden. Kies eerst optie 2 om terug te draaien.')
    needed = needed_rows(project, rows)
    kept = len(rows) - len(needed)
    print(f'{len(needed)} ontbrekende illustraties; {kept} bestaande rollen blijven behouden.', flush=True)
    if not needed:
        return dict(restored=0, kept=kept, warnings=[], unknown=0)
    result = base.install(project, source, needed, after_swap=after_swap, record_factory=manifest_row)
    result['kept'] += kept
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path)
    parser.add_argument('--source', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--recover', action='store_true')
    mode.add_argument('--check-only', action='store_true')
    args = parser.parse_args()
    rows = inventory()
    project = (args.project or base.local.choose(
        'Kies je HUIDIGE volledige app-projectmap met BirdingCompanion.xcodeproj.')).resolve()
    base.local.resources(project)
    if args.recover:
        base.recover(project)
        print('Onderbroken import teruggedraaid. Start opnieuw met optie 1.')
        return
    source = args.source or base.local.choose(
        'Kies de map met reeksen 77–144. ZIPs en uitgepakte reeksen mogen in submappen staan.')
    if args.check_only:
        needed = needed_rows(project, rows)
        base.locate(source, needed)
        print(f'Alle {len(needed)} nog te installeren beelden zijn aanwezig; '
              f'{len(rows) - len(needed)} bestaande rollen behouden. Niets geïnstalleerd.')
        return
    result = install(project, source, rows)
    print(f"Klaar: {result['restored']} illustraties toegevoegd; {result['kept']} bestaande rollen behouden.")
    for warning in result['warnings']:
        print('Bestaande afwijkende/onvolledige rol behouden:', warning['asset'])
    print('Open ditzelfde project in Xcode en kies Product > Run (⌘R) voor je iPhone.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, subprocess.CalledProcessError) as error:
        raise SystemExit('Import gestopt: ' + str(error).replace(
            'Download-alle-reeksen.html', 'Download-reeksen-77-144.html'))
