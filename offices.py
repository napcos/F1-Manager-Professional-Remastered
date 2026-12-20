"""F1man 0.5. Le coordinate degli oggetti si riferiscono agli sfondi approvati."""
import argparse, os
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps, ImageFilter
from hd import ROOT,face
from notes import Agenda

# x0,y0,x1,y1, nome, categoria di appunti (-1 apre la scheda circuito)
SPOTS=[
 [(790,694,1135,845,'Agenda',3),(1185,390,1480,634,'Circuiti',0),
  (368,620,778,840,'Piloti',1),(1310,218,1436,386,'Sviluppo',-2)],
 [(113,405,578,616,'Vettura',2),(592,420,894,666,'Circuiti',0),
  (920,662,1140,757,'Piloti',1),(1280,694,1650,848,'Assetto',2),
  (239,721,579,830,'Agenda',3)]]
ORIGINAL_SPOTS=[
 [(304,381,462,435,'Agenda',3),(469,210,636,356,'Circuiti',0),
  (90,342,291,427,'Piloti',1),(552,119,606,214,'Sviluppo',-2)],
 [(6,209,187,309,'Vettura',2),(199,207,350,334,'Circuiti',0),
  (360,339,469,385,'Piloti',1),(515,339,638,422,'Assetto',2),
  (39,373,188,432,'Agenda',3)]]
ROOMS=['Organizzazione','Sviluppo','Alla gara']

class Offices(Agenda):
    def __init__(self,iso,save):
        super().__init__(iso,save)
        self.room=self.track=0
        self.editing=self.hints=False
        self.rooms=[]
        for name,height in [('organizzazione',848),('sviluppo',862)]:
            if getattr(self,'wide_art',False):
                with Image.open(ROOT/'ambienti'/(name+'-HD.png')) as im:
                    self.rooms.append(im.convert('RGB'))
                continue
            with Image.open(ROOT/'ambienti'/(name+'.png')) as im:
                self.rooms.append(im.crop((0,0,1672,height)).convert('RGB'))
        self.cache=None

    def keyboard(self,scan):
        return {30:('room',0),31:('room',1),32:('room',2),11:('help',0),
                43:('open',3),79:('move',1),80:('move',-1),68:('full',0)}.get(scan)

    def back(self):
        if self.editing:
            if self.confirm:return False
            self.action('return',0)
            return True
        if self.room!=0:
            self.room=0
            return True
        if self.hints:
            self.hints=False
            return True
        return False

    def can_exit(self):
        if super().can_exit():return True
        self.editing=True
        self.status='Salva o premi Esc per uscire senza salvare.'
        return False

    def action(self,cmd,n):
        if cmd=='return':
            self.editing=self.confirm=False
            return
        if self.editing:
            return super().action(cmd,n)
        self.confirm=False
        if cmd=='room':self.room=n
        if cmd=='help':self.hints=not self.hints
        if cmd=='move':
            if self.room==2:self.track=(self.track+n)%len(self.tracks)
            else:self.room=1-self.room
        if cmd=='track':self.track=n
        if cmd=='open':
            if n==-2:self.room=1;return
            self.select(n if n<4 else 2,self.track if n==0 else 2 if n==4 else 0)
            self.status=''
            self.editing=True

    def render(self,W,H):
        self.buttons=[]
        u=min(W/1440,H/810)
        def s(x):return max(1,round(u*x))
        wide=not getattr(self,"original",False) and self.room<2 and 1.76<W/H<1.79
        h=H-max(s(72),round(H*.087))
        if wide:
            src=self.rooms[self.room]
            h=round(W*src.height/src.width)
        # Keep the same bottom baseline across rooms, independently of PCX height.
        nav_top=max(h+s(4),H-s(62))
        nav_bottom=H-s(9)
        def button(box,label,op,on=False,size=23):
            x,y,r,b=box
            if not hasattr(self,'skin'):d.rounded_rectangle(box,radius=s(6),fill='#b8490b' if on else '#25292d',
                                outline='#ffae48' if on else '#878689',width=s(2))
            if not hasattr(self,'skin'):d.line((x+s(7),y+s(3),r-s(7),y+s(3)),fill='#ff902d' if on else '#535960',width=s(2))
            fs=s(size)
            while fs>6 and face(fs).getlength(label)>r-x-s(8):fs-=1
            if not hasattr(self,'skin'):d.text(((x+r)//2,(y+b)//2),label,font=face(fs),fill='white',anchor='mm')
            if hasattr(self,'skin'):
                from classic import menu_bar
                im=menu_bar(r-x,b-y,on,False)
                out.paste(im,(x,y),im)
                d.text(((x+r)//2,(y+b)//2),label,font=face(fs),fill='white',anchor='mm',
                       stroke_width=max(1,s(1)),stroke_fill='#291242')
            self.buttons.append((*box,op))
        if self.editing:
            out=super().render(W,H)
            d=ImageDraw.Draw(out)
            # La testata riserva la parte destra per il ritorno.
            unit=min(H/900,W/1160)
            right=W-round(W*.042)-round(12*unit)
            button((right-round(232*unit),round(40*unit),right,round(95*unit)),
                   '‹  Indietro',('return',0))
            return out
        if self.room<2:
            key=(self.room,W,H,h,getattr(self,"original",False))
            if self.cache is None or self.cache[0]!=key:
                source=self.rooms[self.room]
                if wide:
                    scene=source.resize((W,h),Image.Resampling.LANCZOS)
                else:
                    scene=ImageOps.contain(source,(W,h),Image.Resampling.LANCZOS)
                left,top=(W-scene.width)//2,(h-scene.height)//2
                frame=Image.new('RGB',(W,H),'#101318')
                if (left or top) and getattr(self,'original',False):
                    frame.paste(self.skin.background(W,h))
                elif left or top:
                    bg=ImageOps.fit(source,(max(1,W//16),max(1,h//16))).filter(ImageFilter.GaussianBlur(5))
                    frame.paste(bg.resize((W,h)))
                frame.paste(scene,(left,top))
                self.cache=key,frame,left,top,scene.size
            _,frame,left,top,(sw,sh)=self.cache
            out=frame.copy()
            d=ImageDraw.Draw(out)
            if hasattr(self,'desk'):
                self.desk.draw(self,out,left,top,sw,sh,s)
            else:
                spots=ORIGINAL_SPOTS if getattr(self,'original',False) else SPOTS
                for x,y,r,b,name,cat in spots[self.room]:
                    box=(left+round(x*sw/self.rooms[self.room].width),top+round(y*sh/self.rooms[self.room].height),
                         left+round(r*sw/self.rooms[self.room].width),top+round(b*sh/self.rooms[self.room].height))
                    op=('open',4 if name=='Assetto' else cat)
                    self.buttons.append((*box,op))
                    if self.hints:
                        d.rounded_rectangle(box,radius=s(9),outline='#ffb640',width=s(3))
                        cx,cy=(box[0]+box[2])//2,(box[1]+box[3])//2
                        half=int(face(s(18)).getlength(name)/2)+s(12)
                        d.rounded_rectangle((cx-half,cy-s(19),cx+half,cy+s(19)),s(6),'#151c24')
                        d.text((cx,cy),name,font=face(s(18)),fill='white',anchor='mm')
                button((W-s(65),s(14),W-s(14),s(62)),'?' if not self.hints else '×',('help',0),self.hints)
        elif hasattr(self,'skin'):
            from classic import italic
            from detail import render as detail_render
            out=self.skin.wide(W,H)
            d=ImageDraw.Draw(out)
            x0=(W-round(1440*u))//2
            y0=(h-round(738*u))//2
            def pos(x,y):return x0+round(x*u),y0+round(y*u)
            def box(x,y,w,b):return (*pos(x,y),*pos(x+w,y+b))
            def title(x,y,text,n,color='white',anchor='lm'):
                d.text(pos(x,y),text,font=italic(s(n)),fill=color,anchor=anchor,
                       stroke_width=s(1),stroke_fill='#190e1c')
            gold='#ffca62'
            title(52,54,'CIRCUITI   /   ' + str(self.season.today.year if hasattr(self,'season') else 1997),36,gold)
            title(1388,54,f'{self.track+1:02}   /   {len(self.tracks)}',24,gold,'rm')
            for i,name in enumerate(self.pages[0]):
                button(box(52,98+36*i,401,32),f'{i+1:02}    {name}',('track',i),i==self.track,17)
            self.skin.panel(out,box(491,98,897,603))
            title(532,163,self.pages[0][self.track].upper(),39,gold)
            l,t,r,b=box(532,228,420,303)
            im=detail_render(self.skin.maps[self.track],(r-l,b-t),'sprite',self.skin.detail)
            out.paste(im,(l,t))
            d.rectangle((l,t,r,b),outline='#a89d83',width=s(2))
            laps,length,total=self.tracks[self.track]
            for i,(label,val) in enumerate([('GIRI',str(laps)),('LUNGHEZZA GIRO',f'{length} m'),
                                            ('DISTANZA GARA',f'{total/1000:.3f} km'.replace('.',','))]):
                y=247+i*110
                title(1001,y,label,18,gold)
                title(1001,y+43,val,32)
                d.line((*pos(1001,y+75),*pos(1343,y+75)),fill='#77716d',width=s(1))
            button(box(532,591,416,59),'Note del circuito',('open',0),True,22)
            if hasattr(self,'season'):
                race=self.season.dates[self.track]
                delta=(race-self.season.today).days
                status='GP oggi' if delta==0 else 'GP trascorso' if delta<0 else 'Calendario'
                button(box(974,591,369,59),status+'  •  '+race.strftime('%d.%m.%Y'),('calendar',0),delta==0,20)
            else:title(1343,620,'Simulazione non disponibile',18,'#c7c2ce','rm')
        else:
            out=Image.new('RGB',(W,H),'#151a20')
            d=ImageDraw.Draw(out)
            a=(W-s(1240))//2
            d.text((a,s(44)),'CIRCUITI   /   ' + str(self.season.today.year if hasattr(self,'season') else 1997),fill='#ff9946',font=face(s(27)),anchor='lm')
            for i,row in enumerate(self.tracks):
                y=s(86+37*i)
                button((a,y,a+s(375),y+s(34)),f'{i+1:02}   {self.pages[0][i]}',('track',i),i==self.track,17)
            x=a+s(425)
            d.text((x,s(173)),self.pages[0][self.track],font=face(s(49)),fill='white',anchor='lm')
            laps,length,total=self.tracks[self.track]
            for i,(label,val) in enumerate([('Giri',str(laps)),('Lunghezza giro',f'{length} m'),
                                            ('Distanza gara',f'{total/1000:.3f} km'.replace('.',','))]):
                y=s(283+i*85)
                d.line((x,y+s(39),W-a,y+s(39)),fill='#4f5963',width=s(2))
                d.text((x,y),label,font=face(s(23)),anchor='lm',fill='#b6c1cb')
                d.text((W-a,y),val,font=face(s(32)),anchor='rm',fill='white')
            button((x,s(550),W-a,s(614)),'Apri note del circuito',('open',0),True)
            d.text((x,s(666)),'Scheda del circuito · Simulazione non disponibile',fill='#bbc4cb',
                   font=face(s(18)),anchor='lm')
        d.rectangle((0,h,W,H),fill='#131416')
        d.line((0,h,W,h),fill='#ff8728',width=s(3))
        for i,name in enumerate(ROOMS):
            button((round(W*i/3)+s(9),nav_top,round(W*(i+1)/3)-s(9),nav_bottom),name,('room',i),i==self.room,26)
        return out


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('iso',type=Path)
    p.add_argument('--size',default='1280x720')
    p.add_argument('--room',type=int,choices=[0,1,2],default=0)
    p.add_argument('--hints',action='store_true')
    p.add_argument('--png',type=Path)
    a=p.parse_args()
    save=Path(os.getenv('XDG_DATA_HOME') or Path.home()/'.local/share')/'f1man'/'note.json'
    app=Offices(a.iso,save)
    app.room,app.hints=a.room,a.hints
    w,h=map(int,a.size.split('x'))
    if a.png:app.render(w,h).save(a.png)
    else:
        from window import run
        run(app,w,h)
