"""Agenda adattiva. Risorse e nominativi provengono dalla ISO."""
import native
from assets import read_data
import copy,argparse,calendar,os,subprocess,tempfile,textwrap
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps
from hd import ROOT,View,prepare,face

class Agenda:
    clean=False
    def __init__(self,iso,save):
        v=View(prepare(iso))
        if getattr(self,"use_classic",False):
            from classic import Classic
            self.skin=Classic(v)
        self.base=v.image(v.current(),False)
        rows=read_data(iso,'index').decode('cp850').splitlines()
        def names(key):return [r.split('\t')[2] for r in rows if r.startswith(key+'\t')]
        self.tracks=[tuple(map(int,r.split("\t")[3:6])) for r in rows if r.startswith("STRINFO\t")]
        self.pages=[names('STRECKEN'),names('FAHRER'),['Telaio','Motore','Assetto','Pneumatici','Aerodinamica'],
                    ['Agenda','Strategia','Bilancio','Contratti','Sviluppo']]
        self.file=save
        self.data=native.load(save) if save.exists() else {}
        self.backup=copy.deepcopy(self.data)
        self.cat=self.index=0
        self.month=self.day=1
        self.status=''
        self.cursor=len(self.body)
        self.buttons=[]
        self.confirm=False

    def can_exit(self):
        if self.confirm or self.data==self.backup:return True
        self.confirm=True
        self.status='Esc di nuovo per uscire senza salvare'
        return False

    @property
    def key(self):return f'{self.cat}/{self.index}'
    @property
    def body(self):return self.data.get(self.key,{}).get('text','')
    def select(self,cat,i):
        self.cat,self.index=cat,i
        self.cursor=len(self.body)
        self.month,self.day=self.data.get(self.key,{}).get('date',[1,1])

    def persist(self):
        self.file.parent.mkdir(parents=True,exist_ok=True)
        native.save(self.file,self.data)
        self.backup=copy.deepcopy(self.data)

    def action(self,cmd,n):
        self.confirm=False
        self.status=''
        if cmd=='tab':self.select(n,0)
        elif cmd=='page':self.select(self.cat,n)
        elif cmd=='step':self.select(self.cat,(self.index+n)%len(self.pages[self.cat]))
        elif cmd=='month':
            self.month=(self.month+n-1)%12+1
            self.day=min(self.day,calendar.monthrange(self.season.today.year if hasattr(self,'season') else 1997,self.month)[1])
        elif cmd=='day':self.day=(self.day+n-1)%calendar.monthrange(self.season.today.year if hasattr(self,'season') else 1997,self.month)[1]+1
        elif cmd=='date':
            entry=self.data.setdefault(self.key,{})
            if entry.get('date')==[self.month,self.day]:
                entry.pop('date')
                self.status='Promemoria rimosso'
            else:
                entry['date']=[self.month,self.day]
                self.status='Data salvata'
            self.persist()
            self.status='Note e data salvate' if 'date' in entry else 'Data rimossa e note salvate'
        elif cmd=='save':
            self.persist()
            self.status='Note salvate'
        elif cmd=='undo' and hasattr(self,'backup'):
            self.data[self.key]=self.backup.get(self.key,{}).copy()
            self.select(self.cat,self.index)
        elif cmd=='place':self.cursor=n
        elif cmd=='cursor':self.cursor=max(0,min(self.cursor+n,len(self.body)))
        elif cmd in ('text','back','del','clear'):
            s=self.body
            a=b=self.cursor
            if cmd=='back':a=max(0,a-1)
            if cmd=='del':b+=1
            if cmd=='clear':a,b=0,len(s)
            ins=n if cmd=='text' else ''
            if len(s[:a]+ins+s[b:])>4000:return
            self.data.setdefault(self.key,{})['text']=s[:a]+ins+s[b:]
            self.cursor=a+len(ins)
            self.status='Modificato'

    def render(self,W,H):
        self.buttons=[]
        u=min(H/900,W/1160)
        def px(n):return max(1,round(n*u))
        wood=self.base.crop((0,0,89,456)).resize((px(180),H))
        out=Image.new('RGB',(W,H))
        for i in range(0,W,wood.width):
            out.paste(wood,(i,0));wood=ImageOps.mirror(wood)
        d=ImageDraw.Draw(out)
        def rect(box,c,outline=None):
            d.rectangle(box,fill=c,outline=outline,width=px(1.5))
        def title(box,s,sz=20,col='white',left=False):
            x,y,r,b=box
            size=px(sz)
            while size>6 and face(size).getlength(s)>r-x-px(12):size-=1
            d.text((x+px(10) if left else (x+r)//2,(y+b)//2),s,font=face(size),
                   fill=col,anchor='lm' if left else 'mm')
        def btn(box,s,cmd,n=0,active=False,sz=19,left=False):
            x,y,r,b=box
            self.buttons.append((*box,(cmd,n)))
            if hasattr(self,'skin') and cmd in ('tab','save','undo','clear','date'):
                self.skin.bar(out,box,active)
                title(box,s,sz,'#ffffff',left)
                return
            rect(box,'#963413' if active else '#252e30','#000000')
            rect((x+1,y+1,r-2,b-2),'#b84718' if active else '#475052','#f7a868' if active else '#7c8583')
            title(box,s,sz,'#ffffff',left)
        m=round(W*.042);g=px(12);a=m+g;z=W-a;top=px(26)
        rect((m,top,W-m,H-top),'#621e19','#240c09')
        rect((a-g//2,top+g//2,z+g//2,H-top-g//2),'#222625','#65544a')
        y=top+g;hh=px(60)
        rect((a,y,z,y+hh),'#111719')
        for i in range(18):
            for j in range(4):
                t=hh//4
                x=a+i*t
                rect((x,y+j*t,x+t,y+(j+1)*t),('#ee9440' if i<9 else '#ada58e') if (i+j)%2 else '#3f4039')
        rect((a+g,y+px(6),a+px(145),y+hh-px(6)),'#192022')
        title((a+g,y,a+px(145),y+hh),'NOTE',33)
        title((a+px(280),y,z-px(240),y+hh),self.status,18,'#ffb96a')
        title((z-px(240),y,z,y+hh),'STAGIONE  ' + str(self.season.today.year if hasattr(self,'season') else 1997),21,'#eee4c9')
        y+=hh+g
        for i,s in enumerate(['Circuiti','Piloti','Vettura','Generale']):
            x=a+(z-a)*i//4;r=a+(z-a)*(i+1)//4
            btn((x,y,r-2,y+px(51)),s,'tab',i,i==self.cat,23)
        y+=px(51)+g
        bottom=H-top-g-px(62)
        split=a+max(px(290),round((z-a)*.24))
        names=self.drivers if self.cat==1 and hasattr(self,'drivers') else self.pages[self.cat]
        first=self.index//17*17
        for i,s in enumerate(names[first:first+17]):
            b1=y+(bottom-y)*i//17;b2=y+(bottom-y)*(i+1)//17
            btn((a,b1,split,b2-1),f'{first+i+1:02}   {s}','page',first+i,first+i==self.index,18,True)
        x=split+g
        paper='#faf8ef';ink='#172c3c'
        rect((x,y,z,bottom),paper,'#0e1114')
        title((x+g,y,z-px(215),y+px(64)),names[self.index],32,ink,True)
        btn((z-px(182),y+g,z-px(100),y+px(53)),'‹','step',-1,sz=28)
        btn((z-px(94),y+g,z-g,y+px(53)),'›','step',1,sz=28)
        line=px(38);start=y+px(71);end=bottom-px(69)
        count=max(1,(end-start)//line)
        ft=face(px(21))
        maxwidth=z-x-4*g
        lines=[];offset=0
        for part in self.body.split('\n'):
            while ft.getlength(part)>maxwidth:
                lo,hi=1,len(part)
                while lo+1<hi:
                    mid=(lo+hi)//2
                    if ft.getlength(part[:mid])<=maxwidth:lo=mid
                    else:hi=mid
                lines.append((offset,part[:lo]));offset+=lo;part=part[lo:]
            lines.append((offset,part));offset+=len(part)+1
        ci=max(i for i,(p,_) in enumerate(lines) if p<=self.cursor)
        firstline=max(0,ci-count+1)
        for i in range(count):
            yy=start+i*line
            rect((x+g,yy+line-1,z-g,yy+line),'#c3d0ce')
            if firstline+i<len(lines):
                p,s=lines[firstline+i]
                d.text((x+2*g,yy+line//2),s,font=ft,fill=ink,anchor='lm')
                left=x+2*g
                for k in range(len(s)+1):
                    right=x+2*g+round(ft.getlength(s[:k+1])) if k<len(s) else z-g
                    if right>left:self.buttons.append((left,yy,right,yy+line,('place',p+k)))
                    left=right
                if firstline+i==ci:
                    cx=x+2*g+round(ft.getlength(s[:self.cursor-p]))
                    rect((cx,yy+3,cx+px(2),yy+line-4),'#b44513')
        yy=bottom-px(56)
        title((x+g,yy,x+px(170),bottom-g),'Promemoria',18,ink)
        for i,(cmd,val) in enumerate([('day',self.day),('month',self.month)]):
            xx=x+px(175+144*i)
            btn((xx,yy,xx+px(42),bottom-g),'−',cmd,-1)
            title((xx+px(42),yy,xx+px(92),bottom-g),f'{val:02}',21,ink)
            btn((xx+px(92),yy,xx+px(134),bottom-g),'+',cmd,1)
        on=self.data.get(self.key,{}).get('date')==[self.month,self.day]
        btn((x+px(470),yy,z-g,bottom-g),'Rimuovi data' if on else 'Salva data','date',active=on)
        y=bottom+g
        btn((a,y,split,H-top-g),'Cancella pagina','clear')
        btn((z-px(430),y,z-px(222),H-top-g),'Annulla','undo')
        btn((z-px(210),y,z,H-top-g),'Salva note','save',active=True)

        return out

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('iso',type=Path)
    p.add_argument('--size',default='1440x900')
    p.add_argument('--png',type=Path)
    args=p.parse_args()
    save=Path(os.getenv('XDG_DATA_HOME') or Path.home()/'.local/share')/'f1man'/'note.json'
    app=Agenda(args.iso,save)
    w,h=map(int,args.size.split('x'))
    if args.png:app.render(w,h).save(args.png)
    else:
        from window import run
        run(app,w,h)
