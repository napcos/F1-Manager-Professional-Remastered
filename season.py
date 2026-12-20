"""Calendario dell'edizione italiana. Le date provengono da STRINFO."""
import native
from assets import read_data
import calendar,subprocess
from datetime import date,timedelta
from PIL import ImageDraw
from classic import italic,menu_bar
from hd import ROOT,face

MONTHS='Gennaio Febbraio Marzo Aprile Maggio Giugno Luglio Agosto Settembre Ottobre Novembre Dicembre'.split()
WEEK='LUN MAR MER GIO VEN SAB DOM'.split()

EPOCH=date(1996,12,31)

class Season:
    def __init__(self,iso):
        rows=read_data(iso,'calendar').splitlines()
        self.dates=[date(*map(int,row.split())) for row in rows]
        if any(d.year!=1997 for d in self.dates):raise ValueError('Anno STRINFO non valido')
        self.races=tuple((d-EPOCH).days for d in self.dates)
        native.season_move(1,self.races)
        self.reset()

    @staticmethod
    def read_date(saved):
        if isinstance(saved,str):
            try:day=date.fromisoformat(saved)
            except ValueError:pass
            else:
                if day.year>=1997:return day
        return date(1997,1,1)

    def reset(self,saved=None):
        self.today=self.read_date(saved)
        self.month=self.today.month

        self.dates=[d.replace(year=self.today.year) for d in self.dates]
        self.end=date(self.today.year,12,31)
        self.preparation=self.market_due=False

    def upcoming(self):
        return next((j for j,d in enumerate(self.dates) if d>=self.today),None)

    def advance(self,step,target=None,due=()):
        now=self.today
        i=self.upcoming()
        race=self.dates[i] if i is not None else self.end
        day=timedelta(days=1)
        if now==race:
            if step!=3 or now==self.end:return False
            dest=now+day
        elif step==3:return False
        elif step==1:dest=now+day
        elif step==2 and now.month<12:
            m=now.month+1
            dest=min(race,date(now.year,m,min(now.day,calendar.monthrange(now.year,m)[1])))
        elif step in (0,2):dest=race
        else:return False
        if target:dest=min(dest,target)
        prep=race-3*day if i is not None else None
        if prep and now<prep:dest=min(dest,prep)
        deadlines=[d for d in due if now<d<=dest]
        if deadlines:dest=min(deadlines)
        if dest<=now:return False
        self.market_due=bool(deadlines)
        self.preparation=dest==prep
        self.today=dest
        self.month=dest.month
        return True

def draw_calendar(a,W,H):
    s=a.season
    out=a.skin.wide(W,H)
    d=ImageDraw.Draw(out)
    u=min(W/1440,H/810)
    def xy(x,y):return round(W/2+(x-720)*u),round(H/2+(y-405)*u)
    def rect(x,y,w,h):return (*xy(x,y),*xy(x+w,y+h))
    gold='#ffcb62'
    def text(x,y,label,n=20,color='white',anchor='lm',font=face):
        d.text(xy(x,y),label,font=font(max(7,round(n*u))),anchor=anchor,fill=color,stroke_width=max(1,round(u)),stroke_fill='#190e1c')
    def btn(x,y,w,h,label,op,n=0,on=False):
        l,t,r,b=rect(x,y,w,h)
        im=menu_bar(r-l,b-t,on,False)
        out.paste(im,(l,t),im)
        text(x+w/2,y+h/2,label,19,gold if on else 'white','mm',italic)
        a.buttons.append((l,t,r,b,(op,n)))
    text(55,58,f'CALENDARIO {s.today.year}',25,gold,font=italic)
    text(800,58,'OGGI',18,'white','rm',italic)
    date_display(a,out,*xy(884,58),u)
    alert=race_alert(a)
    if alert:text(420,58,alert,14,gold,'mm')
    btn(545,32,175,51,'Posta ('+str(a.mail.count(s.today))+')','mail',on=bool(a.mail.count(s.today)))
    btn(1010,32,158,51,'Oggi','today')
    btn(1183,32,201,51,'‹  Ufficio','office')
    a.skin.panel(out,rect(54,111,734,420))
    a.skin.panel(out,rect(811,111,573,644))
    if s.month>1:btn(80,131,84,45,'‹','browse_month',-1)
    if s.month<12:btn(678,131,84,45,'›','browse_month',1)
    a.buttons.append((*rect(188,131,466,45),('tick',2)))
    text(421,154,MONTHS[s.month-1].upper(),29,gold,'mm',italic)
    for i,name in enumerate(WEEK):text(126+i*98,212,name,16,'#ceb9f1','mm')
    for day in range(1,calendar.monthrange(s.today.year,s.month)[1]+1):
        now=date(s.today.year,s.month,day)
        x=126+98*now.weekday()
        y=256+46*((day-1+date(s.today.year,s.month,1).weekday())//7)
        gp=now in s.dates
        box=rect(x-43,y-20,86,40)
        if gp or now==s.today:
            d.rounded_rectangle(box,round(8*u),fill='#702991' if gp else '#503e22',
                                outline=gold if now==s.today else '#ce9dfa',width=max(1,round(2*u)))
        if gp:a.buttons.append((*box,('view_track',s.dates.index(now))))
        elif now>s.today:a.buttons.append((*box,('go_day',now)))
        elif now==s.today:a.buttons.append((*box,('tick',1)))
        text(x,y,str(day),21,gold if now==s.today else '#a7a5ad' if now<s.today else 'white','mm')
    text(839,150,'GRAN PREMI',24,gold,font=italic)
    text(1353,150,'17 CIRCUITI',16,'#cfbcee','rm')
    nxt=s.upcoming()
    for i,day in enumerate(s.dates):
        y=198+i*32.5
        row=rect(826,y-15,542,30)
        if i==nxt:d.rectangle(row,fill='#582371')
        elif day.month==s.month:d.rectangle(row,fill='#353045')
        color=gold if i==nxt else '#adaab6' if day<s.today else 'white'
        text(844,y,f'{i+1:02}',16,color)
        text(895,y,day.strftime('%d.%m'),18,color)
        text(1000,y,a.pages[0][i],18,color)
        text(1340,y,'›',24,color,'mm')
        if str(i) in a.weekends:
            text(1235,y,'Risultati' if len(a.weekends[str(i)]['sessions'])==3 else 'Sessioni',14,gold)
            a.buttons.append((*row,('weekend',i)))
        else:a.buttons.append((*row,('show_gp',i)))
    a.skin.panel(out,rect(54,547,734,208))
    race=nxt is not None and s.today==s.dates[nxt]
    if nxt is not None:
        gap=(s.dates[nxt]-s.today).days
        text(79,589,a.pages[0][nxt],26,gold,font=italic)
        text(757,589,'Partenza' if race else 'Tra '+str(gap)+(' giorno' if gap==1 else ' giorni'),20,'white','rm')
    else:text(79,589,'Fine stagione' if s.today==s.end else 'Tutti i GP sono trascorsi',24,gold)
    if a.mail.pending(s.today):
        text(79,638,'Gara in arrivo. Clicca sulla data in alto per proseguire.',18)
        btn(78,674,270,54,'Leggi avviso','mail',on=True)
        btn(370,674,370,54,'Avanza di un giorno','tick',1)
    elif race:
        done=len(a.weekends.get(str(nxt),{}).get('sessions',[]))==3
        text(79,638,'Risultati salvati' if done else 'Libere, qualifiche e gara',17)
        btn(78,674,212,54,'Scheda circuito','view_track',nxt)
        btn(300,674,222,54,'Risultati' if done else 'Partenza','departure',nxt,True)
        if done:btn(532,674,230,54,'Giorno dopo','advance',3)
    elif s.today<s.end:
        text(79,638,'Viola  •  Gran Premio      Oro  •  Oggi      Avanzamento salvato in automatico',15)
        btn(78,674,185,54,'+ 1 giorno','advance',1)
        btn(274,674,185,54,'+ 1 mese','advance',2)
        btn(470,674,292,54,'Prossimo GP' if nxt is not None else 'Fine anno','advance',0,True)
    elif s.today.year<9999:btn(78,674,412,54,f'Inizia stagione {s.today.year+1}','new_year',s.today.year,True)
    btn(1050,124,170,49,'Classifiche','standings')
    return out

def race_alert(a):
    s=a.season
    i=s.upcoming()
    if i is None:return 'Fine stagione' if s.today==s.end else ''
    days=(s.dates[i]-s.today).days
    if days>3:return ''
    return 'GP '+a.pages[0][i]+'   •   '+('Partenza' if not days else 'domani' if days==1 else f'tra {days} giorni')

def date_display(a,out,cx,cy,scale):
    """Due aree di clic contigue sul display degli uffici."""
    s=a.season
    d=ImageDraw.Draw(out)
    half=max(25,round(56*scale))
    h=max(12,round(23*scale))
    border=max(1,round(scale*2))
    d.rounded_rectangle((cx-half,cy-h,cx+half,cy+h),border*2,fill='#0e1014',outline='#92958c',width=border)
    for k,value in enumerate((s.today.day,s.today.month)):
        left=cx+(k-1)*half
        box=(left,cy-h,left+half,cy+h)
        a.buttons.append((*box,('tick',k+1)))
        d.text((left+half//2,cy),f'{value:02}',font=face(max(10,round(25*scale))),fill='white',anchor='mm')
    d.text((cx,cy),'.',font=face(max(10,round(25*scale))),fill='white',anchor='mm')

def office_clock(a,out):
    _,_,left,top,(sw,sh)=a.cache
    if not a.original:
        # Centro del datario sul muro o sul ripiano, relativo alla scena.
        x,y=((464/1754,322/897),(.7515,.653))[a.room]
        cx=left+round(sw*x)
        cy=top+round(sh*y)
        d=ImageDraw.Draw(out)
        label=a.season.today.strftime('%d.%m')
        size=max(6,round(sh*(.025 if a.room else .022)))
        while size>6:
            l,t,r,b=d.textbbox((0,0),label,font=face(size))
            if r-l<=sw*.046 and b-t<=sh*.021:break
            size-=1
        l,t,r,b=d.textbbox((0,0),label,font=face(size))
        d.text((cx-(r+l)//2,cy-(b+t)//2),label,font=face(size),fill='white')
        # Mantieni una zona di clic comoda senza ingrandire la grafica.
        half=round(sw*(.033 if a.room else 47/1754))
        h=round(sh*(.027 if a.room else 21/897))
        for k in (1,2):
            x=cx+(k-2)*half
            a.buttons.append((x,cy-h,x+half,cy+h,('tick',k)))
        return
    x,y=((.16,.41),(.823,.693))[a.room]
    date_display(a,out,left+round(sw*x),top+round(sh*y),min(out.width/1440,out.height/810))
