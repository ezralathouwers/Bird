#!/usr/bin/env python3
"""Install feedback v11 over v10, retaining local artwork, maps, records and signing."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import tempfile
import uuid
import zipfile
from nature_v4_update_project import update_project

ROOT=Path(__file__).resolve().parents[1]


def sha(blob):return hashlib.sha256(blob).hexdigest()


def atomic(path,blob):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,name=tempfile.mkstemp(dir=path.parent,prefix='.feedback-v11-update-')
    try:
        with os.fdopen(fd,'wb') as handle:handle.write(blob);handle.flush();os.fsync(handle.fileno())
        os.replace(name,path)
    finally:Path(name).unlink(missing_ok=True)


def recover(project):
    project=Path(project).resolve();journal=project/'.artwork-api/pending-feedback-v11-update.json'
    if not journal.exists():raise ValueError('Geen onderbroken natuurupdate gevonden.')
    data=json.loads(journal.read_text());backup=Path(data['backup']).resolve()
    if not backup.is_relative_to(project/'.artwork-api/feedback-v11-update-backups'):raise ValueError('Onveilig herstelpad.')
    for row in data['entries']:
        rel=Path(row['path'])
        if rel.is_absolute() or '..' in rel.parts:raise ValueError('Onveilig herstelbestand.')
        target=project/rel
        actual=sha(target.read_bytes()) if target.is_file() else None
        if actual not in (row['oldSHA256'],row['newSHA256']):raise ValueError('Bestand is nadien gewijzigd: '+str(rel))
        if row['oldSHA256'] is not None and sha((backup/rel).read_bytes())!=row['oldSHA256']:raise ValueError('Herstelkopie wijkt af: '+str(rel))
    directories=data.get('createdDirectories',[])
    for value in directories:
        rel=Path(value)
        if rel.is_absolute() or '..' in rel.parts or not (project/rel).resolve().is_relative_to(project):raise ValueError('Onveilige herstelmap.')
    for row in reversed(data['entries']):
        target=project/row['path']
        if row['oldSHA256'] is None:target.unlink(missing_ok=True)
        else:atomic(target,(backup/row['path']).read_bytes())
    for value in sorted(directories,key=lambda item:len(Path(item).parts),reverse=True):
        try:(project/value).rmdir()
        except OSError:pass
    journal.unlink()


def apply(project, after_write=None):
    project=Path(project).resolve();folder=project/'.artwork-api';folder.mkdir(exist_ok=True)
    with (folder/'feedback-v11-update.lock').open('a') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise ValueError('Er loopt al een natuurupdate.') from None
        return _apply(project,after_write)


def payload_bytes(rel, record, plan, archive_cache):
    direct=ROOT/rel
    if direct.is_file():return direct.read_bytes()
    name=record.get('archive')
    if not name or Path(name).name!=name or name not in plan.get('archives',{}):
        raise ValueError('Ontbrekend downloadbestand: '+rel)
    if name not in archive_cache:
        candidates=[ROOT.parent/name,ROOT/name,ROOT/'Scripts'/name]
        archive_path=next((p for p in candidates if p.is_file()),None)
        if archive_path is None:
            raise ValueError('Ontbrekend illustratiepakket: '+name+'. Laat alle illustratie-ZIPs naast de uitgepakte installatiemap staan.')
        blob=archive_path.read_bytes()
        if sha(blob)!=plan['archives'][name]['sha256']:
            raise ValueError('Downloadbestand gewijzigd of onvolledig: '+name)
        archive_cache[name]=blob
    import io
    try:
        with zipfile.ZipFile(io.BytesIO(archive_cache[name])) as archive:
            return archive.read('Birder-Feedback-v11-update/'+rel)
    except (zipfile.BadZipFile,KeyError) as error:
        raise ValueError('Onleesbaar illustratiepakket: '+name) from error


def _apply(project, after_write=None):
    project=Path(project).resolve();config=ROOT/'Docs/FeedbackV11UpdateFiles20261230.json'
    plan=json.loads(config.read_text());journal=project/'.artwork-api/pending-feedback-v11-update.json'
    if journal.exists():raise ValueError('Update onderbroken. Kies eerst optie 2 om terug te draaien.')
    if (project/'.artwork-api/pending-nature-v3-update.json').exists():raise ValueError('Draai eerst de onderbroken Natuurverbanden-v3-update terug met de oorspronkelijke installer.')
    if (project/'.artwork-api/pending-nature-v2-update.json').exists():raise ValueError('Draai eerst de onderbroken Natuurverbanden-v2-update terug met de oorspronkelijke installer.')
    if (project/'.artwork-api/pending-nature-update.json').exists():raise ValueError('Rond eerst de onderbroken eerste Natuurverbanden-update af of draai deze terug met de oorspronkelijke installer.')
    if (project/'.artwork-api/pending-nature-v4-update.json').exists():raise ValueError('Draai eerst de onderbroken Natuurverbanden-v4-update terug met de oorspronkelijke installer.')
    if (project/'.artwork-api/pending-feedback-v10-update.json').exists():raise ValueError('Draai eerst de onderbroken feedback-v10-update terug met de oorspronkelijke installer.')
    if (project/'.artwork-api/pending-feedback-v9-update.json').exists():raise ValueError('Draai eerst de onderbroken feedback-v9-update terug met de oorspronkelijke installer.')
    if (project/'.artwork-api/pending-feedback-v8-update.json').exists():raise ValueError('Draai eerst de onderbroken feedback-v8-update terug met de oorspronkelijke installer.')
    if (project/'.artwork-api/pending-feedback-v7-update.json').exists():raise ValueError('Draai eerst de onderbroken feedback-v7/v7.1-update terug met de oorspronkelijke installer.')
    if (project/'.artwork-api/pending-feedback-v6-update.json').exists():raise ValueError('Draai eerst de onderbroken feedback-v6-update terug met de oorspronkelijke installer.')
    if (project/'.artwork-api/pending-feedback-v5-update.json').exists():raise ValueError('Draai eerst de onderbroken feedback-v5-update terug met de oorspronkelijke installer.')
    if not (project/'BirdingCompanion/Resources/NatureFoods.json').is_file():raise ValueError('Installeer eerst feedback v10 in dit project.')
    changes={};archive_cache={}
    for rel,record in plan['files'].items():
        path=Path(rel)
        if path.is_absolute() or '..' in path.parts:raise ValueError('Onveilig bestand in update.')
        if not path.parts or path.parts[0]!='BirdingCompanion':raise ValueError('De app-update mag geen bestanden buiten BirdingCompanion wijzigen: '+rel)
        new=payload_bytes(rel,record,plan,archive_cache)
        if sha(new)!=record['sha256']:raise ValueError('Downloadbestand gewijzigd: '+rel)
        target=project/rel
        if target.is_symlink() or not target.parent.resolve().is_relative_to(project):raise ValueError('Onveilig doelpad: '+rel)
        old=target.read_bytes() if target.exists() else None
        if old==new:continue
        if old is not None and sha(old) not in record['knownOld']:
            raise ValueError('Onbekende of lokaal aangepaste broncode: '+rel+'. Niets geïnstalleerd.')
        if old is None and record.get('requiredExisting',bool(record['knownOld'])):
            raise ValueError('Ontbrekend appbronbestand: '+rel)
        changes[rel]=(old,new)
    project_rel='BirdingCompanion.xcodeproj/project.pbxproj';path=project/project_rel
    if path.is_symlink() or not path.resolve().is_relative_to(project):raise ValueError('Onveilig projectpad.')
    original=path.read_bytes();updated=update_project(original.decode()).encode()
    if updated!=original:changes[project_rel]=(original,updated)
    if not changes:return 0
    backup=project/'.artwork-api/feedback-v11-update-backups'/uuid.uuid4().hex;backup.mkdir(parents=True)
    created_directories=set()
    for rel in changes:
        parent=(project/rel).parent
        while parent!=project and not parent.exists():
            created_directories.add(str(parent.relative_to(project)));parent=parent.parent
    entries=[]
    for rel,(old,new) in changes.items():
        if old is not None:
            target=backup/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(old)
        entries.append(dict(path=rel,oldSHA256=sha(old) if old is not None else None,newSHA256=sha(new)))
    atomic(journal,json.dumps(dict(backup=str(backup),entries=entries,createdDirectories=sorted(created_directories)),indent=2).encode())
    try:
        for rel,(_,new) in changes.items():
            atomic(project/rel,new)
            if after_write:after_write()
        journal.unlink()
    except BaseException:
        recover(project);raise
    print('Herstelkopie:',backup)
    return len(changes)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--recover',action='store_true');parser.add_argument('--project',type=Path);args=parser.parse_args()
    project=args.project
    if project is None:
        code='on run argv\nreturn POSIX path of (choose folder with prompt (item 1 of argv))\nend run'
        project=Path(subprocess.check_output(['osascript','-e',code,'Kies je HUIDIGE app-projectmap met alle geïmporteerde illustraties en PrivateBirdLifeRanges.'],text=True).strip())
    if not (project/'BirdingCompanion.xcodeproj/project.pbxproj').is_file():raise ValueError('Kies de volledige app-projectmap.')
    if args.recover:
        folder=project/'.artwork-api';folder.mkdir(exist_ok=True)
        with (folder/'feedback-v11-update.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);recover(project)
        print('Onderbroken update teruggedraaid.');return
    count=apply(project)
    print(count,'bestanden bijgewerkt. Bestaande illustraties, privékaarten en appgegevens behouden.')
    print('Open ditzelfde project in Xcode en kies Product > Run (⌘R) voor je iPhone.')


if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError,subprocess.CalledProcessError) as error:raise SystemExit('Update gestopt: '+str(error))
