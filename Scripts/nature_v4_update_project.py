"""Register food data in the existing nature project without altering signing."""
import hashlib,re
from nature_update_project import update_project as previous_update
from field_update_project import object_span,append_array

def update_project(text):
    text=previous_update(text)
    path='BirdingCompanion/Resources/NatureFoods.json'
    ref=hashlib.sha1(('nature-ref:'+path).encode()).hexdigest()[:24].upper()
    build=hashlib.sha1(('nature-build:'+path).encode()).hexdigest()[:24].upper()
    for key,value in {
        ref:f'{ref} = {{ isa = PBXFileReference; lastKnownFileType = text.json; path = "{path}"; sourceTree = SOURCE_ROOT; }};\n',
        build:f'{build} = {{ isa = PBXBuildFile; fileRef = {ref}; }};\n'
    }.items():
        try:object_span(text,key)
        except ValueError:
            match=re.search(r'\bobjects\s*=\s*\{',text)
            if not match:raise ValueError('Geen Xcode-objecten gevonden.')
            text=text[:match.end()]+'\n'+value+text[match.end():]
    text=append_array(text,'8ECC8B5D05B79F879ACDF1A2','files',[build])
    return append_array(text,'DC76E9F0C0006E8F919E0C51','children',[ref])
