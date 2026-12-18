#!/usr/bin/env python3
"""Local export and checks for single-mix SDR product films. No network or publishing."""
import argparse, json, re, subprocess as sp, tempfile, zipfile, os
from fractions import Fraction
from html.parser import HTMLParser
from pathlib import Path

def need(ok, msg):
    if not ok: raise SystemExit(msg)

def streams(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))['streams']

def track(f,kind):
    out=[v for v in streams(f) if v['codec_type']==kind]
    need(len(out)==1,f'{f} needs one {kind} stream')
    return out[0]

def digest(path):
    return sp.check_output(['ffmpeg','-nostdin','-v','error','-i',path,'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-']).decode().strip()

def dimensions(v):
    return (v['width'],v['height'])

def movie(f):
    v=track(f,'video')
    rate=Fraction(v['avg_frame_rate'])
    need(rate>0 and rate==Fraction(v['r_frame_rate']) and 'nb_frames' in v, 'Use a constant frame rate MP4')
    need(abs(float(v.get('start_time',0)))<.001,'Video has an offset. Resolve timing before export.')
    n=int(v['nb_frames'])
    need(abs(n/float(rate)-float(v['duration']))<.5/float(rate),'Check frame count and duration')
    return dimensions(v), rate, n

def confirm_mix(source,out):
    a,b=track(source,'audio'),track(out,'audio')
    for k in ['codec_name','channels','sample_rate']:
        need(a[k]==b[k],f'Audio {k} differs')
    for k in ['start_time','duration']:
        need(abs(float(a[k])-float(b[k]))<.001,f'Audio {k} differs')
    need(digest(source)==digest(out),'Audio data differs')

def produce(args):
    inp=args.render.resolve()
    size,fps,n=movie(inp)
    audio=args.keep_mix or inp
    has_audio=any(s['codec_type']=='audio' for s in streams(audio))
    if args.keep_mix:
        a=track(audio,'audio')
        need(a['codec_name']=='aac','Use approved AAC for exact MP4 stream copy')
        need(abs(float(a['start_time']))<.001 and abs(float(a['duration'])-n/float(fps))<=.51/float(fps),'Mix timing differs. Retime the picture first.')
    if has_audio:track(audio,'audio')
    name=args.out
    need(name.suffix.lower()=='.mp4' and not name.exists(),'Choose an unused MP4 output')
    target=size
    video=['-c:v','copy']
    if args.hd:
        w,h=size
        need(min(w,h)>=1080,'Avoid upscaling. Supply a larger master.')
        target=(round(540*w/min(w,h))*2,round(540*h/min(w,h))*2)
        need(track(inp,'video').get('color_transfer') not in ('smpte2084','arib-std-b67'),'Use an SDR source')
        video=['-vf',f'scale={target[0]}:{target[1]}:flags=lanczos','-c:v','libx264','-pix_fmt','yuv420p','-crf','14','-preset','fast','-threads','6']
    with tempfile.TemporaryDirectory(dir=name.parent) as td:
        temp=Path(td)/'checked.mp4'
        cmd=['ffmpeg','-nostdin','-v','error','-xerror','-n','-i',inp]
        if args.keep_mix:cmd+=['-i',audio]
        cmd+=['-map','0:v:0']
        if has_audio:cmd+=['-map','1:a:0' if args.keep_mix else '0:a:0']
        sp.run([*cmd,*video,'-map_metadata','-1','-c:a','copy','-movflags','+faststart',temp],check=True)
        need(movie(temp)==(target,fps,n),'Video properties changed')
        if has_audio:confirm_mix(audio,temp)
        os.link(temp,name)
    print(name,target,str(fps)+' fps',n,'frames','audio verified' if has_audio else 'silent')

class Captions(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows=[]
        self.level=0
    def handle_starttag(self,t,pairs):
        attrs=dict(pairs)
        if self.level:
            if t=='br':self.text.append('\n')
            elif t==self.tag:self.level+=1
        elif 'cap' in attrs.get('class','').split():
            self.level=1
            self.tag=t
            self.text=[]
            self.a=Fraction(attrs['data-start'])
            self.b=self.a+Fraction(attrs['data-duration'])
    def handle_data(self,text):
        if self.level:self.text.append(text)
    def handle_endtag(self,t):
        if self.level and t==self.tag:
            self.level-=1
            if not self.level:
                line=''.join(self.text).strip()
                a,b=round(self.a*1000),round(self.b*1000)
                need(line and b>a>=0 and (not self.rows or a>=self.rows[-1][1]),'Empty, overlapping or unsorted captions')
                self.rows.append((a,b,line))

def timestamp(ms):
    h,r=divmod(ms,3600000)
    m,r=divmod(r,60000)
    s,r=divmod(r,1000)
    return f'{h:02}:{m:02}:{s:02},{r:03}'

def read_caps(path):
    reader=Captions()
    reader.feed(path.read_text())
    reader.close()
    need(reader.rows and not reader.level,'No complete .cap elements')
    return reader.rows

def subtitles(args):
    rows=read_caps(args.html)
    if args.baseline:
        old=read_caps(args.baseline)
        need([x[:2] for x in old]==[x[:2] for x in rows],'Caption timing changed')
        print('Changed lines:',[n for n,(o,r) in enumerate(zip(old,rows),1) if o!=r])
    with args.out.open('x',encoding='utf-8') as out:
        for i,(a,b,line) in enumerate(rows,1):
            out.write(f'{i}\n{timestamp(a)} --> {timestamp(b)}\n{line}\n\n')
    print(len(rows),'captions')

def pack(args):
    root=args.project.resolve()
    files={'index.html','hyperframes.json'}
    for opt in ['package.json','meta.json','SPEC.md','STORYBOARD.md','REVIEW.md','EDITING.md']:
        if (root/opt).is_file():files.add(opt)
    files.update(args.include)
    pending=list(files)
    while pending:
        rel=pending.pop()
        f=root/rel
        need(not Path(rel).is_absolute() and f.resolve()==f and f.is_file() and '..' not in Path(rel).parts and not any(x.startswith('.') for x in Path(rel).parts),f'Unsafe or missing file {rel}')
        if f.suffix.lower() not in ('.html','.css','.js'):continue
        text=f.read_text()
        for asset in re.findall(r"""["'(]((?:assets|compositions)/[^"'()?#]+)""",text):
            need('$' not in asset,'Replace dynamic paths with static paths for packaging')
            if asset not in files:
                pending.append(asset)
                files.add(asset)
    need(args.out.suffix.lower()=='.zip','Expected a ZIP')
    with zipfile.ZipFile(args.out,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for rel in sorted(files):z.write(root/rel,root.name+'/'+rel)
    with zipfile.ZipFile(args.out) as z:
        need(z.testzip() is None,'ZIP integrity failure')
    print(len(files),'files. Review included assets before sharing.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    cmds=parser.add_subparsers(dest='cmd',required=True)
    for name,func,key in [('export',produce,'render'),('srt',subtitles,'html'),('pack',pack,'project')]:
        c=cmds.add_parser(name)
        c.add_argument(key,type=Path)
        c.add_argument('out',type=Path)
        c.set_defaults(run=func)
        if name=='export':
            c.add_argument('--keep-mix',type=Path)
            c.add_argument('--hd',action='store_true')
        if name=='srt':c.add_argument('--baseline',type=Path)
        if name=='pack':c.add_argument('--include',action='append',default=[])
    args=parser.parse_args()
    args.run(args)
