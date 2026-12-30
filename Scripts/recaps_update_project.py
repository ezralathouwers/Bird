"""Register recap sources without replacing local Xcode settings or other objects."""
import hashlib,re
from field_update_project import object_span,append_array

def update_project(text):
    refs=[];builds=[]
    for path in ['BirdingCompanion/Features/Recaps/RecapModels.swift','BirdingCompanion/Features/Recaps/RecapViews.swift']:
        ref=hashlib.sha1(('recaps-ref:'+path).encode()).hexdigest()[:24].upper()
        build=hashlib.sha1(('recaps-build:'+path).encode()).hexdigest()[:24].upper()
        for key,value in {
            ref:f'{ref} = {{ isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = "{path}"; sourceTree = SOURCE_ROOT; }};\n',
            build:f'{build} = {{ isa = PBXBuildFile; fileRef = {ref}; }};\n'
        }.items():
            try:object_span(text,key)
            except ValueError:
                match=re.search(r'\bobjects\s*=\s*\{',text)
                if not match:raise ValueError('Geen Xcode-objecten gevonden.')
                text=text[:match.end()]+'\n'+value+text[match.end():]
        refs.append(ref);builds.append(build)
    text=append_array(text,'949D493B91791558E87BC5D7','files',builds)
    return append_array(text,'DC76E9F0C0006E8F919E0C51','children',refs)
