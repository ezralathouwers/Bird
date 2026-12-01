#!/usr/bin/env python3
"""Import the owner's 40 approved chat illustrations. Offline; never generates images."""
import argparse
import fcntl
import json
from pathlib import Path
import subprocess
import restore_previous_artwork as carryover
import local_artwork_import as local
import artwork_api_repairs as transactions

ROOT = Path(__file__).resolve().parents[1]


def install(project, payload=None):
    payload = Path(payload or ROOT / 'Illustraties').resolve()
    approval = json.loads((ROOT / 'Docs/CHAT_ILLUSTRATIONS_20261130.json').read_text())
    expected = {(r['speciesID'], r['role']): r for r in approval['images']}
    manifest = json.loads((payload / 'ArtworkManifest.json').read_text())
    actual = {(r['speciesID'], r['view']): r for r in manifest}
    if len(expected) != 40 or len(manifest) != 40 or set(actual) != set(expected):
        raise ValueError('Het pakket moet exact de 40 goedgekeurde beelden bevatten.')
    for key, row in actual.items():
        approved = expected[key]
        acceptance = row.get('ownerAcceptance', {})
        folder = payload / 'Assets.xcassets' / (row['asset'] + '.imageset')
        if (not approved.get('ownerAccepted') or row.get('sha256') != approved['sha256']
                or acceptance.get('sha256') != approved['sha256']
                or acceptance.get('method') != 'bulk-user-accepted-unreviewed'
                or transactions.image_hashes(folder) != {approved['sha256']}):
            raise ValueError('Bestand of goedkeuring gewijzigd: ' + row['asset'])
    return carryover.restore_resources(payload, project)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path)
    parser.add_argument('--recover', action='store_true')
    args = parser.parse_args()
    project = args.project or local.choose('Kies je huidige volledige Birder app-projectmap met BirdingCompanion.xcodeproj.')
    local.resources(project)
    if args.recover:
        (project / '.artwork-api').mkdir(exist_ok=True)
        with (project / '.artwork-api/local-import.lock').open('a') as lock, transactions.project_lock(project) as journal:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            transactions.recover(project, journal)
        print('Onderbroken import teruggedraaid.')
        return
    result = install(project)
    print(f"{result['restored']} illustraties toegevoegd; {result['kept']} bestaande beelden behouden.")
    if result['warnings']:
        print('Bestaande onvolledige/afwijkende beelden ongewijzigd behouden:')
        for warning in result['warnings']: print(' - ' + warning['asset'])
    if result['unknown']: print(result['unknown'], 'beelden overgeslagen: soort-ID ontbreekt in deze projectversie.')
    print('Open ditzelfde project in Xcode en installeer opnieuw op je iPhone.')


if __name__ == '__main__':
    try: main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        raise SystemExit('Import gestopt: ' + str(error))
