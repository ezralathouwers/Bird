#!/usr/bin/env python3
"""Update only the live banner layout in an existing Birder project."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

RELATIVE = Path('BirdingCompanion/Features/Sessions/SessionsView.swift')
ART = '''                                if let scene = SessionHabitatProjection.scene(session: active, logs: store.observations(in: active)) {
                                    SessionHabitatArtwork(scene: scene).frame(width: 80, height: 60)
                                }
'''
OLD = '.background(FieldGuideTheme.khaki.opacity(0.15), in: RoundedRectangle(cornerRadius: 12)).padding(.horizontal, 20).padding(.bottom, 16)'
NEW = '''.background(FieldGuideTheme.khaki.opacity(0.15), in: RoundedRectangle(cornerRadius: 12))
                        .padding(.horizontal, 20).padding(.top, 28).padding(.bottom, -12)'''


def transform(source):
    if source.count(NEW) == 1 and ART not in source:
        return source
    if source.count(ART) != 1 or source.count(OLD) != 1:
        raise ValueError('Deze broncode wijkt af. Er is niets gewijzigd; bezorg SessionsView.swift voor een passende update.')
    return source.replace(ART, '', 1).replace(OLD, NEW, 1)


def apply(project):
    project = Path(project).resolve()
    target = project / RELATIVE
    if target.is_symlink() or not target.resolve().is_relative_to(project):
        raise ValueError('Onveilig bronbestandpad.')
    original = target.read_bytes()
    updated = transform(original.decode('utf-8')).encode('utf-8')
    if original == updated:
        print('Deze aanpassing is al geïnstalleerd.')
        return
    backup_dir = project / '.birder-live-banner-backups'
    if backup_dir.is_symlink():
        raise ValueError('Onveilig herstelpad.')
    backup_dir.mkdir(exist_ok=True)
    fd, backup = tempfile.mkstemp(prefix='SessionsView-', suffix='.swift', dir=backup_dir)
    with os.fdopen(fd, 'wb') as handle:
        handle.write(original)
        handle.flush()
        os.fsync(handle.fileno())
    fd, staged = tempfile.mkstemp(prefix='.live-banner-', dir=target.parent)
    try:
        with os.fdopen(fd, 'wb') as handle:
            handle.write(updated)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(staged, target.stat().st_mode & 0o777)
        if target.read_bytes() != original:
            raise ValueError('Bronbestand is ondertussen gewijzigd; probeer opnieuw.')
        os.replace(staged, target)
    finally:
        Path(staged).unlink(missing_ok=True)
    print('Livesessiebalk bijgewerkt. Herstelkopie:', backup)
    print('Open ditzelfde app-project in Xcode en bouw de app opnieuw.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path)
    args = parser.parse_args()
    project = args.project
    if project is None:
        code = 'return POSIX path of (choose folder with prompt "Kies je HUIDIGE volledige Birder app-projectmap")'
        project = Path(subprocess.check_output(['osascript', '-e', code], text=True).strip())
    if not (project / 'BirdingCompanion.xcodeproj/project.pbxproj').is_file():
        raise ValueError('Kies de volledige app-projectmap met BirdingCompanion.xcodeproj.')
    apply(project)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        raise SystemExit('Update gestopt: ' + str(error))
