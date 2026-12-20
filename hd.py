"""F1man 0.3 • rendering offline e visualizzatore SDL."""
import argparse, hashlib, os, subprocess, tempfile
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent
CACHE = Path(os.getenv('XDG_CACHE_HOME') or Path.home()/'.cache')/'f1man'
FONT = os.getenv('F1MAN_FONT','DejaVuSans-Bold.ttf')
MODES = ['Originale','HD Classic','HD Wide','Remastered']
SECTIONS = ['Sfondi','Sprite','Caratteri','USER_I','ORIGIN_I']
BG = '#10171f'
ACCENT = '#ff644d'

def prepare(iso):
    if iso is None:return ROOT/'data'/'risorse03.bin'
    digest = hashlib.sha256()
    with iso.open('rb') as f:
        for buf in iter(lambda:f.read(2**20),b''):
            digest.update(buf)
    folder = CACHE/digest.hexdigest()
    folder.mkdir(parents=True,exist_ok=True)
    pack = folder/'risorse03.bin'
    if not pack.exists():
        with tempfile.TemporaryDirectory(dir=folder) as temp:
            path = Path(temp)/'pack'
            with path.open('wb') as out, (folder/'lettura.log').open('w') as err:
                subprocess.run([ROOT/'gallery',iso,'--pack'],stdout=out,stderr=err,check=True)
            path.replace(pack)
    return pack

def scale2x(a):
    p = np.pad(a,1,mode='edge')
    b,d,f,h = p[:-2,1:-1],p[1:-1,:-2],p[1:-1,2:],p[2:,1:-1]
    mask = (b!=h)&(d!=f)
    out = np.empty((a.shape[0]*2,a.shape[1]*2),np.uint8)
    for y,x,u,v in [(0,0,d,b),(0,1,b,f),(1,0,d,h),(1,1,h,f)]:
        out[y::2,x::2] = np.where(mask&(u==v),u,a)
    return out

@lru_cache(maxsize=32)
def face(size):
    return ImageFont.truetype(FONT,size)

def text(draw,xy,s,size,color='white',anchor='lm'):
    draw.text(xy,s,font=face(max(8,int(size))),fill=color,anchor=anchor)

class View:
    def __init__(self,pack):
        self.folder = pack.parent
        self.groups = [[] for _ in SECTIONS]
        self.pals = [bytes(i for i in range(256) for _ in range(3))]
        self.glyphs = {}
        with pack.open('rb') as f:
            if f.readline()!=b'F1HD03\n': raise ValueError('Cache incompatibile')
            while True:
                line = f.readline(128)
                if line==b'END\n': break
                src,key,w,h,t,n = line.decode().split()
                w,h,t,n = map(int,(w,h,t,n))
                if not (0<w<=4096 and 0<h<=4096 and n in (768,w*h,w*h+768)):
                    raise ValueError('Dimensioni errate')
                data = f.read(n)
                if len(data)!=n: raise ValueError('Cache incompleta')
                if src=='PAL':
                    self.pals.append(data)
                    continue
                rec = (src,key,w,h,t,data)
                if src=='F1_I' and key.startswith('54/'):
                    self.glyphs[int(key.split('/')[1])] = rec
                section = {'PCX':0,'F1_I':1,'USER_I':3,'ORIGIN_I':4}[src]
                self.groups[section].append(rec)
        self.groups[2] = [self.glyphs[k] for k in sorted(self.glyphs)]
        self.section,self.mode,self.pal,self.zoom = 0,2,0,1
        self.indices = [0]*5
        self.clean = False
        self.buttons = []

    def step(self,delta):
        s=self.section
        self.indices[s]=(self.indices[s]+delta)%(6 if s==2 else len(self.groups[s]))

    def current(self):
        return self.groups[self.section][self.indices[self.section]]

    def image(self,r,hd):
        src,key,w,h,t,data = r
        a = np.frombuffer(data,dtype=np.uint8,count=w*h).reshape(h,w)
        if hd and t!=2 and max(w,h)<=512:
            a = scale2x(scale2x(a))
        pal = data[-768:] if t==2 else self.pals[self.pal]
        im = Image.fromarray(np.frombuffer(pal,np.uint8).reshape(256,3)[a])
        if t==0:
            im.putalpha(Image.fromarray((a!=0).astype(np.uint8)*255))
        return im

    def enhance(self,rec,exe):
        if rec[0]!='PCX': raise ValueError('IA solo per PCX')
        target = self.folder/('ai-'+rec[1]+'.png')
        if target.exists(): return
        with tempfile.TemporaryDirectory(dir=self.folder) as temp:
            src,dst = Path(temp)/'in.png',Path(temp)/'out.png'
            self.image(rec,False).save(src)
            subprocess.run([exe,'-i',src,'-o',dst,'-s','4','-n','realesrgan-x4plus'],check=True)
            with Image.open(dst) as im:
                im.load()
                if im.size!=(4*rec[2],4*rec[3]): raise ValueError('Scala IA errata')
            dst.replace(target)

    def fonts(self,out,box):
        x,y,w,h=box
        d=ImageDraw.Draw(out)
        s=max(10,min(h//11,w//24))
        sample=['MONZA','IMOLA','SUZUKA','SPA','SILVERSTONE','ESTORIL'][self.indices[2]%6]
        for i,title in enumerate(['Bitmap originale','Scale4x','Vettoriale · DejaVu Sans']):
            top=y+h*i//3
            text(d,(x+w//2,top+s*.45),title,s*.46,'#9bafc3','mm')
            if i==2:
                text(d,(x+w//2,top+h*.2),sample,s*1.52,'white','mm')
                continue
            for j,c in enumerate(sample):
                glyph=self.image(self.glyphs[ord(c)-65],bool(i))
                size=(2*s,round(1.75*s))
                glyph=glyph.resize(size,Image.Resampling.NEAREST)
                out.paste(glyph,(x+w//2+(2*j-len(sample))*s,int(top+h*.2-size[1]/2)),glyph)

    def render(self,W,H):
        out=Image.new('RGB',(W,H),BG)
        d=ImageDraw.Draw(out)
        self.buttons=[]
        u=max(10,min(W/55,H/32)*self.zoom)
        header=0 if self.clean else int(min(H*.16,3*u))
        x,y,w,h=0,header,W,H-2*header
        rec=self.current()
        src,key,rw,rh,t,_=rec
        label='Bitmap' if not self.mode else 'Scale4x' if max(rw,rh)<=512 else 'Lanczos'
        if self.section==2:
            self.fonts(out,(x,y,w,h))
            label='Confronto'
        else:
            im=self.image(rec,self.mode!=0)
            if t==2:
                label='Originale' if not self.mode else 'Lanczos'
                ai=self.folder/('ai-'+key+'.png')
                if self.mode==3 and ai.exists():
                    with Image.open(ai) as f: im=f.convert('RGB')
                    label='IA 4×'
                elif self.mode==3: label='Lanczos + nitidezza'
            factor=min(w/rw,h/rh)
            size=max(1,round(rw*factor)),max(1,round(rh*factor))
            if self.mode>=2 and t==2 and size[0]<w:
                # Riempimento separato, l'immagine centrale resta integra.
                from PIL import ImageOps
                side=ImageOps.fit(im,(max(1,w//16),max(1,h//16))).filter(ImageFilter.GaussianBlur(5))
                side=Image.blend(side,Image.new('RGB',side.size,BG),.58)
                out.paste(side.resize((w,h)),(0,y))
            im=im.resize(size,Image.Resampling.LANCZOS if self.mode else Image.Resampling.NEAREST)
            if label=='Lanczos + nitidezza':
                im=im.filter(ImageFilter.UnsharpMask(radius=2,percent=85,threshold=4))
            out.paste(im,((w-size[0])//2,y+(h-size[1])//2),im if im.mode=='RGBA' else None)
        if not self.clean:
            def bar(top,items):
                unit=W/len(items)
                for i,(name,action,active) in enumerate(items):
                    l,r=round(i*unit),round((i+1)*unit)
                    d.rectangle((l,top,r-1,top+header-1),fill='#263447' if active else BG)
                    if active:d.rectangle((l,top,r-1,top+2),fill=ACCENT)
                    fs=min(u,header*.49)
                    while fs>8 and face(int(fs)).getlength(name)>unit*.92: fs-=1
                    text(d,((l+r)//2,top+header//2),name,fs,'white' if active else '#c6d5e5','mm')
                    self.buttons.append((l,top,r,top+header,action))
            bar(0,[(name,('section',i),self.section==i) for i,name in enumerate(SECTIONS)])
            detail=label if t==2 or self.section==2 else ('Grigi' if not self.pal else 'Palette '+str(self.pal-1))
            if self.section==2: key='54'
            bar(H-header,[('‹',('step',-1),False),(src+' '+key,('step',1),False),
                          ('›',('step',1),False),(MODES[self.mode],('mode',1),True),
                          (detail,('palette',1),False),('Schermo',('full',0),False)])
        return out

    def action(self,cmd,n):
        if cmd=='section': self.section=n
        if cmd=='step': self.step(n)
        if cmd=='mode': self.mode=(self.mode+n)%4
        if cmd=='palette': self.pal=(self.pal+n)%len(self.pals)
        if cmd=='clean': self.clean=not self.clean
        if cmd=='zoom': self.zoom=max(1,min(3,self.zoom+n*.25))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('iso',type=Path)
    p.add_argument('--size',default='1280x800')
    p.add_argument('--mode',type=int,choices=range(4),default=2)
    p.add_argument('--section',type=int,choices=range(5),default=0)
    p.add_argument('--index',type=int,default=0)
    p.add_argument('--clean',action='store_true')
    p.add_argument('--png',type=Path)
    p.add_argument('--ai',metavar='ESEGUIBILE')
    p.add_argument('--all',action='store_true')
    opts=p.parse_args()
    W,H=map(int,opts.size.lower().split('x'))
    if not (480<=W<=8192 and 320<=H<=8192): p.error('Dimensione fuori intervallo')
    v=View(prepare(opts.iso))
    v.mode,v.section,v.clean=opts.mode,opts.section,opts.clean
    v.step(opts.index)
    if opts.ai:
        for rec in v.groups[0] if opts.all else [v.current()]:
            v.enhance(rec,opts.ai)
        v.mode=3
    if opts.png: v.render(W,H).save(opts.png)
    else:
        from window import run
        run(v,W,H)
