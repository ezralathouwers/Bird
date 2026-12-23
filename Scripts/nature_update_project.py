"""Register nature sources/resources without changing local signing or targets."""
import hashlib,re
from field_update_project import object_span,append_array

def update_project(text):
    defs={};sources=[];resources=[];refs=[]
    for path,kind in [
        ('BirdingCompanion/Models/NatureElement.swift','sourcecode.swift'),
        ('BirdingCompanion/Features/Nature/NatureViews.swift','sourcecode.swift'),
        ('BirdingCompanion/Resources/NatureElements.json','text.json'),
        ('BirdingCompanion/Resources/NatureArtworkProvenance.json','text.json')]:
        ref=hashlib.sha1(('nature-ref:'+path).encode()).hexdigest()[:24].upper()
        build=hashlib.sha1(('nature-build:'+path).encode()).hexdigest()[:24].upper()
        defs[ref]=f'{ref} = {{ isa = PBXFileReference; lastKnownFileType = {kind}; path = "{path}"; sourceTree = SOURCE_ROOT; }};\n'
        defs[build]=f'{build} = {{ isa = PBXBuildFile; fileRef = {ref}; }};\n'
        refs.append(ref);(sources if kind=='sourcecode.swift' else resources).append(build)
    for key,value in defs.items():
        try:object_span(text,key)
        except ValueError:
            match=re.search(r'\bobjects\s*=\s*\{',text)
            if not match:raise ValueError('Geen Xcode-objecten gevonden.')
            text=text[:match.end()]+'\n'+value+text[match.end():]
    text=append_array(text,'949D493B91791558E87BC5D7','files',sources)
    text=append_array(text,'8ECC8B5D05B79F879ACDF1A2','files',resources)
    return append_array(text,'DC76E9F0C0006E8F919E0C51','children',refs)
