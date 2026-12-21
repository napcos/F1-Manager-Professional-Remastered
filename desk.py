"""Interazioni sulle coordinate logiche della scena, prima del ridimensionamento."""
from assets import read_data
import subprocess
import native
from PIL import ImageDraw
from hd import ROOT,face

# Indice nei record HLP, etichetta, destinazione, coordinate per il disegno alternativo.
MAPS=(
 {1:('Meccanici',('staff',0),(311, 348, 442, 518)),
  2:('Ingegneri',('engineers',-1),(514, 271, 611, 477)),
  5:('Calendario',('calendar',0),(844, 718, 986, 797)),
  6:('Note',('open',3),(986, 725, 1136, 830)),
  7:('Cambia sfondo',('toggle_art',0),(1187, 661, 1287, 704)),
  10:('Piloti',('manage',0),(1180, 268, 1287, 340)),
  12:('Bilancio',('ledger',0),(1209, 416, 1405, 578)),
  15:('Banca / Sponsor',('phone',0),(445, 627, 809, 842))},
 {1:('Cambia sfondo',('toggle_art',0),(839, 655, 949, 721)),
  2:('Calendario',('calendar',0),(646, 806, 1007, 895)),
  3:('Note',('open',3),(1007, 771, 1199, 854)),
  4:('Banca / Sponsor',('phone',0),(988, 649, 1184, 745)),
  9:('Progettazione',('department_link',2),(553, 271, 710, 398)),
  11:('Bilancio',('ledger',0),(710, 421, 919, 578)),
  12:('Vetture',('department_link',4),(137, 398, 626, 592)),
  13:('Sviluppo',('department_link',1),(1024, 383, 1100, 513)),
  14:('Fabbrica',('factory',0),(1171, 349, 1355, 538))})
HELP={
 'Meccanici':'Gestisci organico, stipendi e premi dei cinque reparti.',
 'Ingegneri':'Consulta gli ingegneri assegnati e gli stipendi.',
 'Calendario':'Consulta le date dei Gran Premi e fai avanzare la stagione.',
 'Note':'Apri il taccuino per scrivere o leggere gli appunti.',
 'Cambia sfondo':'Alterna il fondale originale e la versione rimasterizzata.',
 'Piloti':'Consulta i piloti, confronta i contratti o cambia formazione.',
 'Bilancio':'Consulta il bilancio stagionale e i movimenti mensili.',
 'Banca / Sponsor':'Scegli tra il riepilogo di cassa e la ricerca degli sponsor.',
 'Progettazione':'Consulta la vista generale dei componenti della vettura.',
 'Vetture':'Apri la schermata delle monoposto in fabbrica.',
 'Sviluppo':'Consulta la schermata di produzione.',
 'Fabbrica':'Entra in fabbrica e consulta i reparti tecnici.'}

class Desk:
    def __init__(self,iso):
        self.maps=[{},{}]
        data=read_data(iso,'offices')
        for line in data.splitlines():
            file,i,*coords=line.split()
            self.maps[int(file==b'ENTBUERO')][int(i)]=tuple(map(int,coords))
        self.shortcuts=False
        self.reset()

    def reset(self):
        self.spots=[]
        self.hot=None
        self.held=False
        self.dialog=None

    def hit(self,x,y):
        return native.hit(self.spots,x,y,False)

    def motion(self,x,y):
        item=None if self.dialog else self.hit(x,y)
        changed=self.hot!=item
        self.hot=item
        return changed

    def draw(self,app,out,left,top,sw,sh,s):
        d=ImageDraw.Draw(out)
        w,h=app.rooms[app.room].size
        self.spots=[]
        for i,(label,op,alt) in MAPS[app.room].items():
            l,t,r,b=self.maps[app.room][i] if app.original else alt
            box=(left+round(l*sw/w),top+round(t*sh/h),left+round(r*sw/w),top+round(b*sh/h))
            self.spots.append((*box,label,op))
            app.buttons.append((*box,op))
        if self.hot not in self.spots:self.hot=None
        self.labels=[]
        for spot in self.spots:
            l,t,r,b,label,op=spot
            active=spot==self.hot
            if not (active or self.held or app.hints):continue
            color='#ffce55' if active else '#c6a9f6'
            d.rounded_rectangle((l,t,r-1,b-1),s(6),outline=color,width=s(2))
            text=label+('   ?' if active else '')
            f=face(s(16))
            half=round(f.getlength(text)/2)+s(9)
            x=max(half+2,min(out.width-half-2,(l+r)//2))
            y=max(s(22),t-s(20)) if active and not (self.held or app.hints) else (t+b)//2
            # Prefer the object centre, then move crowded labels above or below.
            for step in (0,-1,1,-2,2,-3,3):
                cy=max(top+s(19),min(top+sh-s(19),y+step*s(39)))
                tag=(x-half,cy-s(17),x+half,cy+s(17))
                if all(tag[2]+s(3)<=a or tag[0]>=c+s(3) or tag[3]+s(3)<=b0 or tag[1]>=e+s(3)
                       for a,b0,c,e in self.labels):break
            self.labels.append(tag)
            if step:
                d.line((x,cy,(l+r)//2,(t+b)//2),fill=color,width=s(2))
            y=cy
            d.rounded_rectangle(tag,s(6),fill='#17101f',outline=color)
            d.text((x,y),text,anchor='mm',font=f,fill='white')

    def popup(self,app,out):
        d=ImageDraw.Draw(out)
        W,H=out.size
        u=min(W/1440,H/810)
        def rect(x,y,w,h):
            l,t=round(W/2+x*u),round(H/2+y*u)
            return l,t,l+round(w*u),t+round(h*u)
        def label(y,text,sz):
            d.text((W//2,H//2+round(y*u)),text,anchor='mm',font=face(max(7,round(sz*u))),fill='white')
        def button(x,y,w,name,op):
            box=rect(x,y,w,52)
            app.skin.bar(out,box)
            d.text(((box[0]+box[2])//2,(box[1]+box[3])//2),name,font=face(max(7,round(21*u))),anchor='mm',fill='white')
            app.buttons.append((*box,op))
        app.buttons=[]
        app.skin.panel(out,rect(-390,-145,780,290))
        if self.dialog=='phone':
            label(-92,'TELEFONO',29)
            button(-356,-56,330,'Banca',('bank',0))
            button(26,-56,330,'Sponsor',('sponsors',0))
            button(-165,4,330,'Merchandising',('shop',0))
        else:
            label(-82,self.dialog,29)
            label(-14,HELP[self.dialog],19)
        button(-142,65,284,'Indietro',('close_dialog',0))
