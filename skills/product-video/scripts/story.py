#!/usr/bin/env python3
"""Turn an approved timed JSON brief into editable HyperFrames scenes."""
import argparse, html, json, re, shutil, math
from pathlib import Path

def need(ok, message):
    if not ok:
        raise SystemExit(message)

def esc(s):
    return html.escape(str(s),quote=True)

def num(x):
    need(type(x) in (int,float) and math.isfinite(x),'Expected a finite number')
    return x

def secs(x):
    return f"{x:.8f}".rstrip('0').rstrip('.')

def build(plan, root):
    data=json.loads(plan.read_text())
    index=root/'index.html'
    need(index.is_file() and not index.is_symlink() and (root/'hyperframes.json').is_file(),'Use a fresh HyperFrames init scaffold')
    starter=index.read_text()
    need('>Title</h1>' in starter and starter.count('class="clip"')==1 and not any((root/x).exists() for x in ('compositions','starter.html.bak','assets/product')), 'Work in a new blank scaffold. Existing project protected.')
    need(not (root/'assets').is_symlink(),'Use a local assets folder')
    assets={}
    def media(name,ext):
        need(isinstance(name,str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]+',name) and Path(name).suffix.lower() in ext.split(),f'Check asset name or format: {name}')
        src=plan.parent/name
        need(src.is_file() and not src.is_symlink(),f'Missing local file: {name}')
        assets[name]=src
        return 'assets/product/'+name
    font=media(data['font'],'.ttf .woff2 .otf')
    face='@font-face{font-family:ProductFace;font-weight:600;src:url("'+font+'")}'
    dark,mid,accent=data['colors']
    need(all(re.fullmatch('#[0-9a-fA-F]{6}',x) for x in (dark,mid,accent)),'Use three hex colors')
    layout=data.get('layout','landscape')
    need(layout in ('landscape','portrait','square'),'Check layout')
    w,h={'landscape':(1920,1080),'portrait':(1080,1920),'square':(1080,1080)}[layout]
    dims=f'data-width="{w}" data-height="{h}"'
    fps=num(data.get('fps',30))
    end=num(data['seconds'])
    need(0<fps<=120 and end>0 and abs(round(end*fps)-end*fps)<.001,'Use an integer number of frames')
    wide=w>h
    shots=data['shots']
    need(shots and shots[0]['start']==0,'First shot starts at zero')
    scenes={}
    hosts=[]
    def mount(key,start,duration,body,css,js,caps=False):
        t=secs(duration)
        kind='captions' if caps else 'graphics'
        hosts.append(f'<div id="host-{key}" class="clip" data-composition-id="{key}" data-composition-src="compositions/{key}.html" {dims} data-start="{secs(start)}" data-duration="{t}" data-track-index="{int(caps)}" data-track-kind="{kind}" style="position:absolute;inset:0;z-index:{int(caps)}"></div>')
        if not caps:
            body=f'<div id="stage-{key}" class="clip" data-start="0" data-duration="{t}" data-track-index="0" style="position:absolute;inset:0" data-layout-allow-overlap>{body}</div>'
        scenes[key]=f'''<template>
<style>{face}
#root{{position:absolute;inset:0;overflow:hidden;font:600 42px/1.26 ProductFace,sans-serif;color:white}}
{css}</style>
<div id="root" data-composition-id="{key}" {dims} data-layout-allow-overlap>{body}</div>
<script>
const tl=gsap.timeline({{paused:true}});
{js}
window.__timelines["{key}"]=tl;
</script>
</template>'''
    for i,s in enumerate(shots):
        key=s['id']
        need(re.fullmatch('[a-z][a-z0-9-]*',key) and key not in scenes and key not in ('main','captions','root'),'Invalid or repeated shot id')
        start=num(s['start'])
        d=round(num(shots[i+1]['start'] if i+1<len(shots) else end)-start,8)
        need(d>=1.0,'Starter scenes need at least 1 s each')
        kind=s['kind']
        need(kind in ('hero','detail','cta'),'Check shot kind')
        detail=kind=='detail'
        final=kind=='cta'
        foreground=dark if detail else '#ffffff'
        punch=mid if detail else accent
        bg='linear-gradient(125deg,#ffffff,#e9efff)' if detail else f'radial-gradient(ellipse at 72% 16%,{mid},{dark} 85%)'
        ext='.jpg .jpeg .png .webp'
        mediafile=media(s['image'],ext)
        pic=f'<img src="{mediafile}" alt="">'
        js=''
        if s.get('after'):
            after=media(s['after'],ext)
            change=num(s['change'])
            need(0<=change<=d-.24,'Set change in shot-local seconds')
            pic+=f'<img class="changed" src="{after}" alt="">'
            js+=f'tl.fromTo(".changed",{{opacity:0}},{{opacity:1,duration:.20}},{change});\n'
        tx,ty,zoom=map(num,s.get('focus',[50,50,1.06 if detail else 1]))
        need(0<=tx<=100 and 0<=ty<=100 and 1<=zoom<=4,'Check focus values')
        headline=s["headline"]
        need(1<=len(headline)<=3 and all(isinstance(l,str) and l.strip() for l in headline),'Use 1–3 short headline lines')
        copy=''.join(f'<div class="phrase">{esc(line)}</div>' for line in headline)
        label=esc(s.get('label',data['brand']))
        body=f'''<div class="rule"></div>
<div class="visual"><div class="lens" data-layout-allow-overflow>{pic}</div></div>
<div class="copy"><div class="label">{label}</div>{copy}</div>'''
        if final:
            art='left:36%;top:12%;width:28%;height:24%'
            text='left:9%;top:41%;width:82%;text-align:center'
        elif wide:
            art='left:44%;top:12%;width:51%;height:65%'
            text='left:9%;top:26%;width:34%'
        else:
            art='left:8%;top:39%;width:84%;height:40%'
            text='left:9%;top:9%;width:82%;text-align:center'
        if h>w:
            # Keep essential graphics clear of the vertical apps' shared UI.
            if final:
                art='left:304px;top:318px;width:304px;height:304px'
                text='left:136px;top:684px;width:640px;text-align:center'
            else:
                art='left:136px;top:617px;width:640px;height:434px'
                text='left:136px;top:310px;width:640px;text-align:center'
        size=82 if wide else (59 if h>w else 52)
        size=num(s.get('size',size))
        need(0<size and not (h>w and not final and len(headline)*size*1.24>230),'Shorten the portrait headline or adjust size')
        css=f'''
#root{{background:{bg};color:{foreground}}}
.visual{{position:absolute;{art};overflow:hidden;border-radius:20px}}
.lens{{position:absolute;inset:0;transform-origin:{tx}% {ty}%}}
.lens img{{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}}
.copy{{position:absolute;{text}}}
.label{{font-size:{36 if wide else 34}px;margin-bottom:18px}}
.phrase{{font-size:{size}px;white-space:nowrap;line-height:1.24}}
.phrase:last-child{{color:{punch}}}
.rule{{position:absolute;top:4.5%;left:6%;height:5px;width:88%;transform-origin:left;background:{punch};opacity:.72}}
'''
        js+=f'''
tl.fromTo(".rule",{{scaleX:0}},{{scaleX:1,ease:"power3.inOut",duration:.68}},0);
tl.fromTo(".visual",{{y:58,scale:.935,opacity:.45}},{{y:0,scale:1,opacity:1,ease:"power4.out",duration:.62}},0);
tl.fromTo(".label,.phrase",{{opacity:0,y:42}},{{opacity:1,y:0,duration:.52,stagger:.08,ease:"power3.out"}},.04);
'''
        if zoom>1:
            js+=f'tl.to(".lens",{{scale:{zoom},duration:{min(.72,d*.32)},ease:"power3.inOut"}},{min(d*.37,1.25)});'
        mount(key,start,d,body,css,js)
    groups=[]
    prior=0
    for i,(a,b,text) in enumerate(data.get("captions",[])):
        need(prior<=num(a)<num(b)<=end and text.strip(),f'Check caption {i+1}')
        prior=b
        groups.append(f'<div id="cap-{i}" class="cap clip" data-start="{secs(a)}" data-duration="{secs(b-a)}" data-track-index="0"><span>{esc(text)}</span></div>')
    if groups:
        anchor='left:132px;bottom:700px;width:646px' if h>w else 'bottom:10.5%;width:100%'
        mount('captions',0,end,'\n'.join(groups),f'.cap{{position:absolute;{anchor};text-align:center}} .cap span{{display:inline-block;max-width:{90 if h>w else 77}%;font-size:{38 if h>w else 42}px;padding:8px 22px;border-radius:12px;background:{dark};color:white}}','',True)
    if data.get('mix'):
        audio=media(data['mix'],'.wav .m4a .mp3 .aac')
        hosts.append(f'<audio id="mix" class="clip" data-start="0" data-duration="{end}" data-track-index="2" src="{audio}" data-volume="1"></audio>')
    html=f'''<!doctype html>
<html><head><meta charset="utf-8"><title>{esc(data['brand'])}</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>body{{margin:0;background:{dark}}}#root{{position:relative;width:{w}px;height:{h}px;overflow:hidden}}</style>
</head><body><div id="root" data-composition-id="main" {dims} data-fps="{fps}" data-start="0" data-duration="{end}">
{chr(10).join(hosts)}
</div><script>window.__timelines=window.__timelines||{{}};window.__timelines["main"]=gsap.timeline({{paused:true}});</script></body></html>'''
    (root/'assets/product').mkdir(parents=True)
    (root/'compositions').mkdir()
    for name,path in assets.items(): shutil.copyfile(path,root/'assets/product'/name)
    for key,content in scenes.items(): (root/'compositions'/f'{key}.html').write_text(content)
    shutil.copyfile(index,root/'starter.html.bak')
    index.write_text(html)
    print(f'{len(shots)} scenes, {len(groups)} captions, {w}x{h}, {end}s')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('brief',type=Path)
    parser.add_argument('fresh_project',type=Path)
    a=parser.parse_args()
    build(a.brief,a.fresh_project)
