"""Trattative per la prossima stagione, indipendenti dalla formazione del 1997."""
from datetime import date,timedelta
from economy import DosRandom,rival_salary,money
from messages import Notice
import native

class Market:
    def __init__(self,a,history=None):
        self.owners={i:t for t,pair in enumerate(a.pairs) if t!=a.team for i in pair}
        self.next_grid=None
        self.history=[]
        self.live={}
        self.slot=self.group=self.page=0
        self.pick=None
        self.percent=100
        if isinstance(history,list):
            for row in history:
                if not isinstance(row,list) or len(row)!=5:continue
                old,i,rate,stamp,state=row
                if not all(type(v)==int for v in (old,i,rate)) or not isinstance(stamp,str):continue
                if not (0<=old<59 and 0<=i<59 and 75<=rate<=175):continue
                try:day=date.fromisoformat(stamp)
                except ValueError:continue
                if not date(a.season.today.year,1,1)<=day<=a.season.today:continue
                if state not in ('pending','won','lost','signed','cancel'):continue
                if state in ('pending','won','signed'):
                    if old not in a.pair or old in a.contracts.signed or i in a.pair or old in self.live or self.taken(i):continue
                    self.live[old]=row
                self.history.append(row)

    def october(self,a,saved=None):
        if a.season.today.month<10 or self.next_grid is not None:return
        reserved=(a.retiring-set(a.pair))|{r[1] for r in self.live.values()}
        roster=[p.copy() for p in a.pairs]
        roster[a.team]=a.pair.copy()
        grid=saved if saved is not None else native.rival_market(
            a.seed ^ (a.season.today.year*2654435761),a.team,roster,
            a.finance.levels,a.eco.drivers,reserved)
        if not isinstance(grid,list) or len(grid)!=19 or any(
                type(p)!=list or len(p)!=2 for p in grid) or grid[a.team]!=[-1,-1]:
            raise ValueError('Griglia mercato')
        ids=[i for t,p in enumerate(grid) if t!=a.team for i in p]
        if (any(type(i)!=int or not 0<=i<59 for i in ids) or len(set(ids))!=36
                or set(ids).intersection(reserved.union(a.pair))):
            raise ValueError('Pilota già impegnato')
        self.next_grid=grid
        changes=sum(i not in roster[t] for t,p in enumerate(grid) if t!=a.team for i in p)
        a.mail.items.append(Notice(date(a.season.today.year,10,1),'rival-grid',
            'Mercato delle scuderie','Ufficio contratti',
            (f'Nuovi ingaggi delle rivali   {changes}',
             'Nel mercato puoi verificare la squadra',
             'di destinazione di ciascun pilota.')))
        a.mail.items.sort(key=lambda e:e.day)

    def destination(self,i):
        if self.next_grid is None:return None
        return next((t for t,pair in enumerate(self.next_grid) if i in pair),None)

    def taken(self,i):
        return any(row[1]==i for row in self.live.values())

    def pool(self,a):
        ids=set(self.owners) if self.group else set(a.candidates())
        return sorted(ids,key=lambda i:(-a.eco.drivers[i].talent,a.drivers[i]))

    def select(self,a,i):
        self.pick=i
        self.group=int(i in self.owners)
        self.page=self.pool(a).index(i)//7
        self.percent=100

    def open(self,a,slot=0):
        self.slot=slot
        row=self.live.get(a.pair[slot])
        self.group=0
        self.select(a,row[1] if row else self.pool(a)[0])
        a.screen='market'

    def quote(self,a,i,stamp):
        p=a.eco.drivers[i]
        rng=DosRandom(date.fromisoformat(stamp).toordinal()*97+i*101+a.team)
        rival=self.owners.get(i)
        if rival is None:
            teams=[t for t in range(19) if t!=a.team]
            rival=teams[rng.draw(0,len(teams)-1)]
        bid=rival_salary(p.annual,rng)
        minimum=p.annual*(90+p.talent//5+(5 if i in self.owners else 0))//100
        return rival,bid,minimum

    def due(self,row):
        return date.fromisoformat(row[3])+timedelta(days=3)

    def resolve(self,a):
        for old,row in list(self.live.items()):
            if row[4]!='pending' or self.due(row)>a.season.today:continue
            _,i,rate,stamp,_=row
            _,bid,minimum=self.quote(a,i,stamp)
            offered=a.eco.drivers[i].annual*rate//100
            row[4]='won' if offered>=minimum and offered>bid else 'lost'
            if row[4]=='lost':del self.live[old]
        self.notices(a)

    def notices(self,a):
        a.mail.items=[e for e in a.mail.items if not e.key.startswith('bid-')]
        for j,row in enumerate(self.history):
            old,i,rate,stamp,status=row
            if status in ('pending','cancel'):continue
            rival,bid,_=self.quote(a,i,stamp)
            label={'won':'Accettata','signed':'Firmato','lost':'Rifiutata'}[status]
            a.mail.items.append(Notice(self.due(row),'bid-'+str(j),label+' • '+a.drivers[i],
                'Mercato piloti',(a.drivers[i]+' • Prossima stagione',
                 'La tua offerta     '+money(a.eco.drivers[i].annual*rate//100),
                 a.teams[rival]+'     '+money(bid),
                 {'won':'Conferma la firma nel mercato.','lost':'Puoi presentare una nuova offerta.',
                  'signed':'Accordo registrato per la prossima stagione.'}[status])))
        a.mail.items.sort(key=lambda e:e.day)

    def action(self,a,cmd,n):
        old=a.pair[self.slot]
        row=self.live.get(old)
        if cmd=='manage':a.screen='drivers'
        elif cmd=='market_slot':self.open(a,n)
        elif cmd=='market_group' and not row:
            self.group=n
            self.select(a,self.pool(a)[0])
        elif cmd=='market_page' and not row:
            pool=self.pool(a)
            self.select(a,pool[((self.page+n)%((len(pool)+6)//7))*7])
        elif cmd=='market_select' and not row and n in self.pool(a):self.select(a,n)
        elif cmd=='market_rate' and not row:self.percent=max(75,min(175,self.percent+n*5))
        elif cmd=='bid' and not row and old not in a.contracts.signed:
            if self.pick in a.retiring or self.destination(self.pick) is not None or self.taken(self.pick) or a.season.today>date(a.season.today.year,12,28):return
            self.live[old]=[old,self.pick,self.percent,a.season.today.isoformat(),'pending']
            self.history.append(self.live[old])
            a.store()
        elif row and cmd=='withdraw' and row[4]!='signed':
            row[4]='cancel'
            del self.live[old]
            self.notices(a)
            a.store()
        elif row and cmd=='market_sign' and row[4]=='won':
            row[4]='signed'
            self.notices(a)
            a.mail.update_contracts(a)
            a.store()
        elif cmd=='calendar':
            a.screen='calendar'
            a.season.month=a.season.today.month

def draw(a,btn,txt,d,rect,out):
    m=a.market
    gold='#ffcb62'
    old=a.pair[m.slot]
    row=m.live.get(old)
    for k,i in enumerate(a.pair):
        btn(60+670*k,178,646,50,f'Sedile {k+1}   /   '+a.drivers[i],'market_slot',k,k==m.slot,20)
    a.skin.panel(out,rect(60,246,605,514))
    a.skin.panel(out,rect(684,246,692,514))
    if row or old in a.contracts.signed:
        txt(91,299,'POSTO RISERVATO',24,gold)
        txt(91,370,'Titolare attuale',19)
        txt(91,411,a.drivers[old],29,width=532)
        txt(91,495,'Prossima stagione',19)
        txt(91,537,a.drivers[row[1] if row else old],29,gold,532)
        if not row:
            txt(717,303,'Rinnovo già firmato',28,gold)
            txt(717,367,'Scegli un altro sedile per fare offerte.',22)
            return
    else:
        for j,label in enumerate(['Liberi','Altre scuderie']):
            btn(79+j*288,261,274,46,label,'market_group',j,m.group==j,19)
        ids=m.pool(a)
        for j,i in enumerate(ids[m.page*7:m.page*7+7]):
            y=320+j*51
            box=rect(80,y,564,47)
            d.rectangle(box,fill='#582371' if m.pick==i else '#191922')
            txt(94,y+23,a.drivers[i],18,width=265)
            txt(375,y+23,a.teams[m.owners[i]] if i in m.owners else 'Libero',17,'#c9bbdf',180)
            txt(624,y+23,"Ritiro" if i in a.retiring else 'Firma' if m.destination(i) is not None else "Nuovo" if i in a.debuts else str(a.eco.drivers[i].talent),16,gold,60,'rm')
            a.buttons.append((*box,('market_select',i)))
        btn(86,692,110,46,'‹','market_page',-1)
        txt(360,716,f'Talento    /    {m.page+1} di {(len(ids)+6)//7}',18,anchor='mm')
        btn(525,692,110,46,'›','market_page',1)
    i=m.pick
    p=a.eco.drivers[i]
    rate=row[2] if row else m.percent
    stamp=row[3] if row else a.season.today.isoformat()
    rival,bid,minimum=m.quote(a,i,stamp)
    a.skin.portrait(out,i,rect(710,268,114,114))
    txt(846,294,a.drivers[i],28,gold,500)
    txt(846,341,f'Talento  {p.talent}    Forma  {p.form}    Esperienza  {p.experience}',18,width=494)
    for j,(key,value) in enumerate([('Stipendio di riferimento',p.annual),('Richiesta minima',minimum),
                                  ('Offerta rivale • '+a.teams[rival],bid)]):
        txt(712,417+42*j,key,19,width=373)
        txt(1345,417+42*j,money(value),21,anchor='rm')
    txt(712,565,'Offerta annua',19,gold)
    txt(1117,565,money(p.annual*rate//100),23,gold,235,'mm')
    if not row:
        btn(909,543,72,44,'−','market_rate',-1)
        btn(1252,543,75,44,'+','market_rate',1)
        if i in a.retiring:msg="Ritiro a fine stagione"
        elif m.destination(i) is not None:
            msg='Firmato per il prossimo anno con '+a.teams[m.destination(i)]
        elif m.taken(i):msg='È già in trattativa per l’altro sedile.'
        elif a.season.today>date(a.season.today.year,12,28):msg='Termine per le offerte superato il 28 dicembre.'
        else:
            msg='Una stagione. Risposta dopo tre giorni di gioco.'
            btn(715,678,626,54,'Invia offerta per la prossima stagione','bid',active=True)
    else:
        msg={'pending':f'Risposta prevista il {m.due(row):%d.%m.%Y}',
             'won':'Offerta accettata. La firma blocca il sedile.',
             'signed':'Accordo firmato per la prossima stagione.'}[row[4]]
        if row[4]!='signed':
            btn(710,678,260,54,'Ritira offerta','withdraw')
            if row[4]=='won':btn(989,678,354,54,'Firma ingaggio','market_sign',active=True)
            else:btn(989,678,354,54,'Calendario','calendar')
    txt(712,630,msg,19,width=630)
