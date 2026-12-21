"""Messaggi derivati dalla data di carriera e dal calendario del CD."""
from dataclasses import dataclass
from datetime import date,timedelta
from calendar import monthrange
from PIL import ImageDraw
from classic import italic,menu_bar
from hd import face

@dataclass(frozen=True)
class Notice:
    day:date
    key:str
    title:str
    sender:str
    lines:tuple
    track:int=-1

class Mail:
    def __init__(self,a):
        self.items=[]
        self.items.append(Notice(date(a.season.today.year,1,1),'start','Inizio stagione','Direzione sportiva',
            ('Il calendario comprende 17 Gran Premi.','Tre giorni prima di ogni gara riceverai','un avviso di preparazione.','Apri il calendario per iniziare.')))
        for m in range(1,13):
            day=date(a.season.today.year,m,monthrange(a.season.today.year,m)[1])
            self.items.append(Notice(day,'month'+str(m),'Fine stagione' if m==12 else 'Chiusura mensile','Amministrazione',
                (('La stagione si conclude qui.' if m==12 else 'È il momento di controllare il preventivo.'),
                 'Verifica gli stipendi, i premi dei piloti','e le eventuali rate del finanziamento.','La cassa non è stata modificata.')))
        for i,day in enumerate(a.season.dates):
            name=a.pages[0][i]
            laps,length,_=a.tracks[i]
            self.items.append(Notice(day-timedelta(days=3),'prep'+str(i),'Preparazione • '+name,'Direzione sportiva',
                (f'Il GP di {name} è fissato per il {day:%d/%m}.',f'Il circuito misura {length} m. Giri previsti: {laps}.',
                 'Controlla la formazione e il piano di','produzione prima della gara.'),i))
            self.items.append(Notice(day,'gp'+str(i),'GP • '+name,'Ufficio gara',
                (f'Oggi è in programma il GP di {name}.','Puoi consultare la scheda del circuito.','Seleziona Partenza e prepara il carico.','Consulta le classifiche dal calendario.'),i))
        self.items.sort(key=lambda e:e.day)
        self.reset(a.season.today)

    def update_contracts(self,a):
        self.items=[e for e in self.items if not e.key.startswith('renew')]
        for i in getattr(a,'pair',[]):
            if i in getattr(a,'retiring',()) or i in a.contracts.signed or (i in a.market.live and a.market.live[i][4]=='signed'):continue
            for day in (date(a.season.today.year,11,1),date(a.season.today.year,12,15)):
                self.items.append(Notice(day,f'renew-{i}-{day.month}',
                    ('Richiesta • ' if day.month==11 else 'Scadenza • ')+a.drivers[i],
                    'Ufficio contratti',(a.drivers[i]+' è in scadenza il 31 dicembre.',
                    'Puoi negoziare stipendio, premi e durata','per la prossima stagione.','I costi attuali restano invariati.')))
        self.items.sort(key=lambda e:e.day)

    def reset(self,today,read=None):
        self.read={e.key for e in self.items if e.day<today} if not isinstance(read,list) else {
            e.key for e in self.items if e.day<=today and e.key in read}
        self.origin='office'
        self.index=0

    def inbox(self,today):
        return [e for e in reversed(self.items) if e.day<=today]

    def count(self,today):
        return sum(e.key not in self.read for e in self.inbox(today))

    def pending(self,today):
        return next((e for e in self.items if e.day==today and e.key.startswith('prep') and e.key not in self.read),None)

    def open(self,a):
        self.origin=a.screen
        entries=self.inbox(a.season.today)
        self.index=next((i for i,e in enumerate(entries) if e.key not in self.read),0)
        a.screen='mail'

    def advance(self,a,n,direct=False,target=None):
        s=a.season
        pending=self.pending(s.today)
        if pending and not direct:
            self.open(a)
            return
        deadlines=[a.market.due(row) for row in a.market.live.values() if row[4]=='pending']
        if not s.advance(n,target,deadlines):return
        if pending:self.read.add(pending.key)
        if a.cargo and a.cargo['gp']!=s.upcoming():a.cargo=None
        import cantieri
        if a.builds:cantieri.sync(a)
        a.cash.settle(a)
        a.engineers.update(a)
        import mercato_tecnici
        mercato_tecnici.events(a.engineers,a)
        import tecnica
        tecnica.update(a)
        if s.market_due:a.market.resolve(a)
        import ricambio
        ricambio.evolve(a)
        ricambio.september(a)
        self.update_contracts(a)
        a.market.october(a)
        if s.market_due:
            self.open(a)
            self.index=0
        elif s.preparation and not direct:
            self.open(a)
        a.store()

    def action(self,a,cmd,n):
        entries=self.inbox(a.season.today)
        e=entries[self.index]
        if cmd=='mail_tech' and e.key.startswith('tech-'):
            self.read.add(e.key)
            a.store()
            a.engineers.open(a,a.engineers.changes[int(e.key.split('-')[1])][2])
        elif cmd=='mail_market' and e.key.startswith('bid-'):
            self.read.add(e.key)
            a.store()
            row=a.market.history[int(e.key.split('-')[1])]
            a.market.open(a,a.pair.index(row[0]) if row[0] in a.pair else 0)
            if row[0] not in a.market.live and row[1] not in a.pair and a.pair[a.market.slot] not in a.market.live:
                a.market.select(a,row[1])
        elif cmd=='mail_renew' and e.key.startswith('renew'):
            i=int(e.key.split('-')[1])
            if i in a.pair:
                self.read.add(e.key)
                a.store()
                if i in a.market.live:a.market.open(a,a.pair.index(i))
                else:a.contracts.open(a,a.pair.index(i))
        elif cmd=='mail_back':a.screen=self.origin
        elif cmd=='mail_select':self.index=max(0,min(n,len(entries)-1))
        elif cmd=='mail_read':
            self.read.add(e.key)
            a.store()
            if e.key.startswith('prep') and e.day==a.season.today:a.screen=self.origin
        elif cmd=='mail_track' and e.track>=0:
            a.room=2
            a.track=e.track
            a.screen='office'
        elif cmd=='mail_ledger':a.screen='ledger';a.from_finance=False
        elif cmd=='mail_calendar':
            a.screen='calendar'
            a.season.month=a.season.today.month

def draw_mail(a,W,H):
    m=a.mail
    today=a.season.today
    entries=m.inbox(today)
    selected=entries[m.index]
    out=a.skin.wide(W,H)
    d=ImageDraw.Draw(out)
    u=min(W/1440,H/810)
    def xy(x,y):return round(W/2+(x-720)*u),round(H/2+(y-405)*u)
    def box(x,y,w,h):return (*xy(x,y),*xy(x+w,y+h))
    gold='#ffcb62'
    def text(x,y,label,n=20,color='white',anchor='lm',font=face,width=650):
        fs=max(7,round(n*u))
        while fs>7 and font(fs).getlength(label)>width*u:fs-=1
        d.text(xy(x,y),label,font=font(fs),anchor=anchor,fill=color,stroke_width=max(1,round(u)),stroke_fill='#190e1c')
    def btn(x,y,w,label,cmd,n=0,on=False):
        l,t,r,b=box(x,y,w,53)
        im=menu_bar(r-l,b-t,on,False)
        out.paste(im,(l,t),im)
        text(x+w/2,y+26,label,20,gold if on else 'white','mm',italic,w-35)
        a.buttons.append((l,t,r,b,(cmd,n)))
    text(55,63,'MESSAGGI  /  '+a.teams[a.team].upper(),34,gold,font=italic)
    text(1105,64,today.strftime('%d.%m.%Y'),24,'white','rm',italic)
    btn(1140,37,240,'‹  Indietro','mail_back')
    a.skin.panel(out,box(55,122,588,620))
    a.skin.panel(out,box(665,122,716,620))
    text(81,167,'POSTA IN ARRIVO',23,gold,font=italic)
    text(615,167,str(m.count(today))+' da leggere',18,'#e1c8ff','rm')
    start=m.index//8*8
    for j,e in enumerate(entries[start:start+8]):
        y=206+j*55
        rect=box(70,y,557,50)
        d.rectangle(rect,fill='#582371' if start+j==m.index else '#191922')
        col=gold if e.key not in m.read else '#bebdca'
        text(86,y+25,e.day.strftime('%d/%m'),18,col)
        text(170,y+25,e.title,19,col,width=436)
        a.buttons.append((*rect,('mail_select',start+j)))
    if start:btn(80,665,163,'Più recenti','mail_select',start-8)
    text(350,691,f'{start//8+1} / {(len(entries)+7)//8}',20,'white','mm')
    if start+8<len(entries):btn(449,665,163,'Precedenti','mail_select',start+8)
    e=selected
    text(700,173,e.sender.upper(),20,'#dec2ff',font=italic)
    text(1345,173,e.day.strftime('%d.%m.%Y'),19,'white','rm')
    text(700,246,e.title,32,gold,font=italic,width=638)
    d.line((*xy(700,282),*xy(1345,282)),fill='#877893',width=max(1,round(u)))
    lines=a.cash.report(e.day.month) if e.key.startswith("month") else e.lines
    for i,line in enumerate(lines):text(700,331+i*42,line,22,width=640)
    if e==m.pending(today):text(700,555,'Tempo fermo fino alla conferma.',20,gold)
    elif e.key in m.read:text(700,555,'Letto',19,'#b3d9b8')
    if e.track>=0:btn(700,642,292,'Scheda circuito','mail_track')
    elif e.key.startswith('tech-'):btn(700,642,292,'Apri reparto','mail_tech')
    elif e.key.startswith('bid-'):btn(700,642,292,'Apri mercato','mail_market')
    elif e.key.startswith('renew'):btn(700,642,292,'Negozia rinnovo','mail_renew')
    elif e.key.startswith('month'):btn(700,642,292,'Bilancio','cash')
    else:btn(700,642,292,'Calendario','mail_calendar')
    if e.key not in m.read:
        btn(1008,642,337,'Conferma avviso' if e==m.pending(today) else 'Segna come letto','mail_read',on=True)
    return out
