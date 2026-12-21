"""Interfaccia italiana ricomposta a runtime dalla ISO."""
from PIL import Image,ImageDraw,ImageOps,ImageFont,ImageFilter
from pathlib import Path
from detail import render as detail_render
from functools import lru_cache

@lru_cache(maxsize=48)
def italic(size):
    return ImageFont.truetype('DejaVuSansCondensed-BoldOblique.ttf',size)

class Classic:
    def __init__(self,v):
        self.detail=True
        self.pcx={i:v.image(v.groups[0][i],False) for i in [0,1,2,12,14,15,16,22,49,51,52,56,83,90,91,92,98]}
        # Mantieni gli indici originali, anche quando il PCX usa segnaposto verdi o magenta.
        self.team_layers={i:v.groups[0][i][-1] for i in (22,49,67,80,90,91,92,102)}
        self.team_palettes=v.pals[33:65]
        self.garage_sprites={int(r[1].split('/')[0]):r[2:] for r in v.groups[1]
                              if 7592<=int(r[1].split('/')[0])<=7630 and r[1].endswith('/0')}
        self.livery_key=None
        self.sponsor_palette=v.groups[0][84][-1][-768:]
        self.track=self.pcx[56]
        self.wood=self.pcx[0].crop((0,0,89,456))
        self.stone=self.pcx[14].crop((195,116,350,336))
        v.pals[0]=v.groups[0][98][-1][-768:]
        v.pal=0
        self.pool=[v.image(r,False) for r in v.groups[3][:115]]
        self.faces=self.pool[:59]
        self.original=[self.pcx[i].crop((0,0,640,435)) for i in (12,1)]
        v.pals[0]=v.groups[0][55][-1][-768:]
        self.badge_sources=[v.image(r,False) for r in v.groups[3] if r[1].startswith('477/')]
        self.badges=[v.image(r,True) for r in v.groups[3] if r[1].startswith('477/')]
        v.pals[0]=v.groups[0][98][-1][-768:]
        self.car_source=v.image(next(r for r in v.groups[1] if r[1]=='324/0'),False)
        self.car=v.image(next(r for r in v.groups[1] if r[1]=='324/0'),True)
        v.pal=23
        tracks={r[1]:r for r in v.groups[1] if 515<=int(r[1].split('/')[0])<=531}
        self.maps=[v.image(tracks[f'{i}/0'],False) for i in range(515,532)]
        v.pal=68
        ids={925,926,927,928,929,931,932,933,935,938,982,983,988}
        self.art={r[1]:v.image(r,False) for r in v.groups[1] if int(r[1].split('/')[0]) in ids}
        self.cache=None

    def team_scene(self,data,team,pic,cars):
        if pic not in self.team_layers:return self.pcx[pic]
        import struct
        # TEAMS.DAT ha due riferimenti consecutivi a record da 4 + 768 byte.
        offset=len(data)-19*1212+team*1212+220
        refs=struct.unpack_from('<II',data,offset)
        index,rem=divmod(refs[0]-10363058,772)
        if rem or index not in range(0,32,2) or refs[1]!=refs[0]+772:
            raise ValueError('Palette scuderia non valida')
        key=(team,index,pic,tuple(cars))
        if key==self.livery_key:return self.livery
        raw=self.team_layers[pic]
        pal=raw[-768:-192]+self.team_palettes[index+int(pic==67)][-192:]
        img=Image.frombytes('P',(640,480),raw[:640*480])
        img.putpalette(pal)
        out=img.convert('RGB')
        if pic==67:
            for car,(x,y) in enumerate(((12,214),(404,214),(225,215))):
                if not cars[car]:continue
                w,h,_,pixels=self.garage_sprites[7592+3*min(team,12)+car]
                sprite=Image.frombytes('P',(w,h),pixels)
                sprite.putpalette(pal)
                out.paste(sprite.convert('RGB'),(x,y),sprite.point([0]+[255]*255,'L'))
        self.livery_key=key
        self.livery=out
        return out

    def background(self,W,H,wood=False):
        if self.cache and self.cache[0]==(W,H,wood):return self.cache[1].copy()
        if not wood:
            out=ImageOps.fit(self.track,(W,H),Image.Resampling.LANCZOS,centering=(.5,.72))
        else:
            tile=self.wood.resize((max(1,round(H*self.wood.width/self.wood.height)),H),Image.Resampling.LANCZOS)
            out=Image.new('RGB',(W,H))
            for x in range(0,W,tile.width):
                out.paste(tile,(x,0));tile=ImageOps.mirror(tile)
            u=min(W/1440,H/810)
            width,height=round(1376*u),round(774*u)
            l,t=(W-width)//2,(H-height)//2
            frame=ImageOps.fit(self.stone,(width,height),Image.Resampling.LANCZOS)
            banner=self.pcx[98].crop((197,23,411,51))
            frame.paste(ImageOps.contain(banner,(round(width*.57),round(height*.09)),Image.Resampling.LANCZOS),
                        (round(width*.017),round(height*.025)))
            out.paste(frame,(l,t))
            d=ImageDraw.Draw(out)
            d.rectangle((l,t,l+width,t+height),outline='#601e12',width=max(2,round(6*u)))
        self.cache=(W,H,wood),out
        return out.copy()

    def wide(self,W,H):
        if getattr(self,'front_size',None)!=(W,H):
            with Image.open(Path(__file__).parent/'ambienti/menu-HD.png') as im:
                self.front_bg=ImageOps.fit(im.convert('RGB'),(W,H),Image.Resampling.LANCZOS)
            self.front_size=W,H
        return self.front_bg.copy()

    def front(self,app,W,H,version):
        out=self.wide(W,H)
        d=ImageDraw.Draw(out)
        u=min(W/940,H/720)
        def s(x):return max(1,round(x*u))
        def title(x,y,text,n,anchor='lm',color='#ffca62'):
            d.text((x+s(2),y+s(3)),text,font=italic(s(n)),anchor=anchor,fill='#150823')
            d.text((x,y),text,font=italic(s(n)),anchor=anchor,fill=color,stroke_width=s(1),stroke_fill='#251037')
        home=app.screen=='home'
        logo=s(680 if home else 390)
        self.logo(out,(W-logo)//2 if home else W-logo-s(24),H//2-s(292) if home else H-s(110),logo)
        if home:
            labels=['NUOVA PARTITA','CONTINUA','CARICA PARTITA','ESCI DAL GIOCO']
            title(s(22),H-s(26),'v'+version,16)
        else:
            labels=['SQUADRA DI PUNTA','SQUADRA MEDIA','SQUADRA DEBOLE','SQUADRA PERSONALE']
            title(s(28),s(42),'LIVELLO DI DIFFICOLTÀ',32)
            title(W-s(28),s(42),'GIOCATORE 1',26,'rm')
            im=self.art['931/0']
            im=detail_render(im,(s(102),s(102*im.height/im.width)),"sprite",self.detail)
            out.paste(im,(s(25),H-s(91)),im)
            title(s(138),H-s(56),'INDIETRO',20)
            app.buttons.append((s(18),H-s(95),s(263),H-s(12),('home',0)))
        w,h=s(710),s(64)
        x=(W-w)//2
        for j,label in enumerate(labels):
            y=H//2+round(u*((-60 if home else -160)+j*77))
            op=(('new','continue','load','quit')[j],0) if home else ('level',j)
            disabled=home and j in (1,2) and not app.saves
            active=app.focus==j and not disabled
            im=menu_bar(w,h,active,disabled)
            out.paste(im,(x,y),im)
            if not disabled:app.buttons.append((x,y,x+w,y+h,op))
            color='#fff9df' if active else '#e1cef9' if not disabled else '#aba0bb'
            title(x+s(52),y+h//2,label,31,color=color)
            if not home:
                title(x+w-s(42),y+h//2,['FACILE','MEDIO','DIFFICILE','LIBERA'][j],20,'rm',color)
            if active:
                d.polygon([(x+s(23),y+s(22)),(x+s(37),y+h//2),(x+s(23),y+s(42))],fill='#ffd364')
        return out

    def logo(self,out,x,y,w):
        im=self.art['928/0']
        h=round(w*im.height/im.width)
        im=detail_render(im,(w,h),"logo",self.detail)
        out.paste(im,(x,y),im)
        d=ImageDraw.Draw(out)
        f=italic(max(7,round(w*.049)))
        label='R E M A S T E R E D'
        cy=y+h+round(.033*w)
        d.text((x+w//2,cy),label,font=f,anchor='mm',fill='#ffce62',
               stroke_width=max(1,round(w*.004)),stroke_fill='#1a0e00')
        for left in (.04,.80):
            start=x+round(left*w)
            d.line((start,cy,start+round(w*.16),cy),fill='#ee9226',width=max(1,round(w*.005)))

    def bar(self,out,box,on=False):
        x,y,r,b=box
        w,h=r-x,b-y
        src=self.art['932/'+str(int(on))]
        # Ricompone i bordi e le caselle della barra lasciando il testo separato.
        edge=min(w//5,max(1,round(h*.57)))
        tail=min(w//3,max(1,round(h*2.7)))
        for a,z,l,right in [(0,19,x,x+edge),(278,281,x+edge,r-tail),(346,444,r-tail,r)]:
            if right<=l:continue
            im=src.crop((a,0,z,41)).resize((right-l,h),Image.Resampling.LANCZOS)
            out.paste(im,(l,y),im)

    def illustration(self,im,size):
        if not self.detail:return ImageOps.contain(im,size,Image.Resampling.LANCZOS)
        source=self.car_source if im is self.car else next((src for src,ref in zip(self.badge_sources,self.badges) if im is ref),None)
        if source is None:return ImageOps.contain(im,size,Image.Resampling.LANCZOS)
        scale=min(size[0]/source.width,size[1]/source.height)
        return detail_render(source,tuple(max(1,round(n*scale)) for n in source.size),'sprite')

    def portrait(self,out,index,box):
        x,y,r,b=box
        im=detail_render(self.faces[index],(r-x,b-y),'portrait',self.detail)
        out.paste(im,(x,y))
        ImageDraw.Draw(out).rectangle(box,outline='#b9b8aa',width=max(1,(r-x)//70))

    def panel(self,out,box):
        x,y,r,b=box
        im=ImageOps.fit(self.stone,(r-x,b-y),Image.Resampling.LANCZOS)
        out.paste(Image.blend(im,Image.new('RGB',im.size,'#030508'),.48),(x,y))
        d=ImageDraw.Draw(out)
        d.rectangle(box,outline='#797b71',width=2)
        d.line((x,b,r,b,r,y),fill='black',width=2)

    def factory(self,app,W,H,version):
        from workshop import draw
        return draw(self,app,W,H)

@lru_cache(maxsize=9)
def menu_bar(w,h,active,disabled):
    scale=2
    W,H=w*scale,h*scale
    im=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(im)
    colors=((152,75,225),(83,14,174),(196,21,145)) if active else ((97,49,164),(49,10,112),(120,16,115))
    if disabled:colors=((67,56,86),(41,30,62),(61,37,77))
    for y in range(H):
        f=y/H*2
        i=int(f)
        d.line((0,y,W,y),fill=tuple(round(a+(b-a)*(f-i)) for a,b in zip(colors[i],colors[i+1])))
    cell=max(1,H//5)
    for row in range(5):
        for col in range(18):
            if (row+col)%2:continue
            x=W-col*cell
            y=row*cell
            alpha=int(138*(1-col/18))
            tile=Image.new('RGBA',(cell,cell),(21,4,91,alpha))
            im.alpha_composite(tile,(x-cell,y))
    mask=Image.new('L',im.size)
    box=(0,0,W-1,H-1)
    ImageDraw.Draw(mask).rounded_rectangle(box,H//2,fill=221 if disabled else 255)
    d.rounded_rectangle(box,H//2,outline='#ffcf6a' if active else '#82609f' if disabled else '#b876ed',width=max(1,H//35))
    im.putalpha(mask)
    return im.resize((w,h),Image.Resampling.LANCZOS)
