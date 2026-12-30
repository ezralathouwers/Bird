"""Measure PNG cutout boundaries and write display regions; never edits image pixels."""
from pathlib import Path
import hashlib,json
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]

def best_gap(scores, preferred):
    groups=[];start=None
    for coordinate,maximum in scores:
        if maximum<=8:
            if start is None:start=coordinate
        elif start is not None:
            groups.append((start,coordinate-1));start=None
    if start is not None:groups.append((start,scores[-1][0]))
    if not groups:return None
    low,high=max(groups,key=lambda g:(g[1]-g[0],-abs((g[0]+g[1])/2-preferred)))
    return (low+high)//2

def inspect(path):
    im=Image.open(path)
    if im.mode!='RGBA':raise ValueError('RGBA ontbreekt: '+str(path))
    a=im.getchannel('A');w,h=im.size
    if a.getextrema()[0]!=0:raise ValueError('Geen volledig transparante achtergrond: '+str(path))
    x=best_gap([(x,a.crop((x,0,x+1,h)).getextrema()[1]) for x in range(round(w*.34),round(w*.6))],w*.48)
    if x is None:raise ValueError('Geen vrije verticale scheiding: '+path.parent.stem)
    y=best_gap([(y,a.crop((0,y,x,y+1)).getextrema()[1]) for y in range(round(h*.14),round(h*.38))],h*.25)
    if y is None:raise ValueError('Geen vrije scheiding blad/plant: '+path.parent.stem)
    boxes=dict(leaf=(0,0,x,y),dynamic=(0,y,x,h),study=(x,0,w,h))
    regions={};metrics={}
    for role,(l,t,r,b) in boxes.items():
        edges=max(a.crop((l,t,r,t+1)).getextrema()[1],a.crop((l,b-1,r,b)).getextrema()[1],a.crop((l,t,l+1,b)).getextrema()[1],a.crop((r-1,t,r,b)).getextrema()[1])
        if edges>8:raise ValueError(f'Illustratie raakt uitsnederand: {path.parent.stem} {role} alpha={edges}')
        bbox=a.crop((l,t,r,b)).point(lambda p:255 if p>8 else 0).getbbox()
        if bbox is None:raise ValueError('Lege illustratie: '+role)
        bw,bh=bbox[2]-bbox[0],bbox[3]-bbox[1]
        if role=='dynamic' and max(bw,bh)<560:raise ValueError('Plantbron te klein: '+path.parent.stem)
        if role=='study' and max(bw,bh)<650:raise ValueError('Detailbron te klein: '+path.parent.stem)
        regions[role]=dict(x=l/w,y=t/h,width=(r-l)/w,height=(b-t)/h)
        metrics[role]=dict(panelWidth=r-l,panelHeight=b-t,paintWidth=bw,paintHeight=bh,edgeAlpha=edges)
    return dict(regions=regions,metrics=metrics,width=w,height=h,sha256=hashlib.sha256(path.read_bytes()).hexdigest())

def main():
    layouts={};quality={};failures=[]
    for path in sorted((ROOT/'BirdingCompanion/Resources/Assets.xcassets').glob('nature-v11-*.imageset/illustration.png')):
        slug=path.parent.stem.removeprefix('nature-v11-')
        try:
            row=inspect(path);layouts['nature:'+slug]=row['regions'];quality['nature:'+slug]=row
        except ValueError as e:failures.append(str(e))
    (ROOT/'Docs/Data/NatureArtworkRegionsV11.json').write_text(json.dumps(layouts,indent=2)+'\n')
    (ROOT/'Docs/NatureArtworkQualityV11_20261230.json').write_text(json.dumps(dict(checked=len(layouts)+len(failures),passed=len(layouts),failures=failures,plants=quality),indent=2)+'\n')
    print(json.dumps(dict(passed=len(layouts),failures=failures),indent=2))
if __name__=='__main__':main()
