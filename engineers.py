"""Archivio degli ingegneri e incarichi interni per carriera."""
import native,mercato_tecnici
from dataclasses import dataclass
from datetime import date
from messages import Notice
from economy import money

DEPTS=['Progettazione','Produzione','Aerodinamica','Assemblaggio','Gara']
ROLES=['Non indicata','Progettista capo','Sviluppatore','Ingegnere per l’aerodinamica','Capo meccanico','Direttore tecnico']

@dataclass(frozen=True)
class Engineer:
    name:str
    role:int
    team:int
    age:int
    months:int
    annual:int
    rating:int
    experience:int
    f1:int

class Directory:
    def __init__(self,a):
        self.people=a.finance.engineers
        self.original=tuple(self.people)
        self.base=[row.copy() for row in a.finance.staff]
        self.heads=[]
        self.changes=[]
        self.origin='office'
        self.filter=self.page=self.selected=0
        self.target=None

    def update(self,a):
        mercato_tecnici.update(self,a)

    def pit_staff(self,a):
        i=self.heads[4]
        return [self.people[i].rating if i is not None else 0,a.finance.staff[a.team][4][0]]

    def bonuses(self,a,points,champion):
        terms=[a.finance.engineer_terms[i] for i in self.heads if i is not None]
        engineers=points*sum(r[0] for r in terms)
        mechanics=points*sum(a.finance.mechanic_rates[a.team*5:a.team*5+5])
        title=sum(r[1] for r in terms) if champion else 0
        return [engineers,mechanics,title]

    def reset(self,a,data=None,state=None):
        mercato_tecnici.setup(self,a,state)
        self.update(a)
        a.finance.staff=[row.copy() for row in self.base]
        self.heads=[None]*5
        self.changes=[]
        self.team=a.team+1
        for i,p in enumerate(self.people):
            if p.team==self.team and p.role:self.heads[p.role-1]=i
        if isinstance(data,list):
            for row in data:
                if not isinstance(row,list) or len(row)!=3:continue
                stamp,i,k=row
                if type(i)!=int or type(k)!=int or not isinstance(stamp,str):continue
                try:day=date.fromisoformat(stamp)
                except ValueError:continue
                if day.year>=1997 and day<=a.season.today and self.valid(i,k):
                    self.move(i,k)
                    self.changes.append(row)
        if state:
            self.heads=state['heads'].copy()
            taken=[j for j in self.heads if j is not None]
            if len(self.heads)!=5 or len(taken)!=len(set(taken)) or any(not 0<=j<76 or self.people[j].team!=self.team for j in taken):
                raise ValueError('Responsabili non validi')
            self.changes=list(data or [])
        import meccanici
        meccanici.sync(a)
        self.sync(a)

    def valid(self,i,k):
        if not (0<=i<len(self.people) and self.people[i].team==self.team and
                0<=k<5 and self.heads[k]!=i):return False
        proposed=self.heads.copy()
        native.place(proposed,i,k)
        return all(proposed[r[1]-1] is None or self.people[proposed[r[1]-1]].months<=12
                   for r in self.future.values() if r[0]==self.team)

    def move(self,i,k):
        native.place(self.heads,i,k)

    def sync(self,a):
        for k,i in enumerate(self.heads):
            n,cost=a.finance.staff[a.team][k][:2]
            p=self.people[i] if i is not None else None
            a.finance.staff[a.team][k]=(n,cost,p.name if p else '',p.annual if p else 0)
        a.mail.items=[m for m in a.mail.items if not m.key.startswith('tech-')]
        for j,(stamp,i,k) in enumerate(self.changes):
            a.mail.items.append(Notice(date.fromisoformat(stamp),'tech-'+str(j),
                'Incarico • '+DEPTS[k],'Direzione tecnica',
                (self.people[i].name+' ha assunto la guida','del reparto '+DEPTS[k]+'.',
                 'La scheda del personale riporta','gli incarichi aggiornati.')))
        a.mail.items.sort(key=lambda m:m.day)

    def pool(self):
        return sorted([i for i,p in enumerate(self.people) if
            self.filter==2 or p.team==(self.team if self.filter==0 else 0)],
            key=lambda i:(-self.people[i].rating,self.people[i].name))

    def open(self,a,dept=-1,origin=None):
        self.offer=None
        self.origin=origin or a.screen
        self.filter=0
        self.target=None
        ids=self.pool()
        self.selected=self.heads[dept] if 0<=dept<5 else None
        if self.selected is None and ids and dept<0:self.selected=ids[0]
        self.page=ids.index(self.selected)//7 if self.selected is not None else 0
        self.vacancy=dept
        a.screen='engineers'

    def action(self,a,cmd,n):
        if cmd.startswith('tech_'):
            if self.target is None:mercato_tecnici.action(self,a,cmd,n)
            return
        self.offer=None
        if cmd=='engineer_back':a.screen=self.origin
        elif cmd=='eng_filter':
            self.filter=n
            self.page=0
            self.selected=next(iter(self.pool()),None)
            self.vacancy=-1
        elif cmd=='eng_page':
            ids=self.pool()
            if ids:
                self.page=(self.page+n)%((len(ids)+6)//7)
                self.selected=ids[7*self.page]
        elif cmd=='eng_pick' and n in self.pool():self.selected=n
        elif cmd=='eng_target' and self.selected is not None and self.valid(self.selected,n):
            self.target=n
            return
        elif cmd=='eng_confirm' and self.target is not None and self.valid(self.selected,self.target):
            self.move(self.selected,self.target)
            self.changes.append([a.season.today.isoformat(),self.selected,self.target])
            self.sync(a)
            a.store()
        self.target=None

def draw(a,btn,txt,d,rect,out):
    e=a.engineers
    gold='#ffcb62'
    panel=lambda x,y,w,h:a.skin.panel(out,rect(x,y,w,h))
    panel(60,185,541,566)
    panel(620,185,756,566)
    for k,name in enumerate(['Scuderia','Liberi','Tutti']):
        btn(77+171*k,205,163,46,name,'eng_filter',k,e.filter==k,18)
    ids=e.pool()
    for j,i in enumerate(ids[e.page*7:e.page*7+7]):
        p=e.people[i]
        y=267+55*j
        box=rect(78,y,506,51)
        d.rectangle(box,fill='#582371' if e.selected==i else '#191922')
        txt(91,y+25,p.name,19,width=258)
        txt(357,y+25,a.teams[p.team-1] if p.team else 'Libero',17,'#d4c3ed',157)
        txt(565,y+25,str(p.rating)+'/5',18,gold,48,'rm')
        a.buttons.append((*box,('eng_pick',i)))
    if not ids:txt(98,320,'Nessun ingegnere in organico',21)
    if len(ids)>7:
        btn(79,679,117,48,'‹','eng_page',-1)
        btn(464,679,117,48,'›','eng_page',1)
    txt(331,703,f'{len(ids)} tecnici   /   {e.page+1} di {max(1,(len(ids)+6)//7)}',18,anchor='mm')
    i=e.selected
    if i is None:
        txt(656,250,DEPTS[e.vacancy] if e.vacancy>=0 else a.teams[a.team],30,gold)
        txt(656,330,'Nessun responsabile assegnato.',23)
        txt(656,391,'Seleziona un tecnico della scuderia per assegnarlo.',20,width=665)
        return
    p=e.people[i]
    own=p.team==e.team
    job=DEPTS[e.heads.index(i)] if i in e.heads else 'Senza reparto' if own or not p.role else DEPTS[p.role-1]
    txt(651,233,p.name,32,gold,510)
    txt(1340,233,f'{p.age} anni',21,anchor='rm')
    if e.book[i][6]:txt(1340,281,str(e.book[i][6])+'% quote',16,gold,115,'rm')
    txt(651,281,ROLES[p.role]+'   /   '+(a.teams[p.team-1] if p.team else 'Libero'),21,width=555 if e.book[i][6] else 675)
    for k,(key,val) in enumerate([('Qualifica',str(p.rating)+' / 5'),('Esperienza',str(p.experience)+' anni'),('In Formula 1',str(p.f1)+' anni'),
                                  ('Stipendio annuo',money(p.annual)),('Quota mensile',money(p.annual//12)),('Mesi residui',f'{p.months} mesi' if p.team else 'Libero')]):
        x=651+350*(k//3)
        y=340+48*(k%3)
        txt(x,y,key,17,'#d7cce3',162)
        txt(x+321,y,val,18,anchor='rm',width=155)
    point,title,_=a.finance.engineer_terms[i]
    txt(651,468,'Premio a punto   '+money(point),16,gold,323)
    txt(1001,468,'Costruttori   '+money(title),16,gold,325)
    d.line(rect(650,485,690,0),fill='#77766d')
    if e.target is None:mercato_tecnici.draw(e,a,btn,txt)
    if not own or e.offer is not None:return
    if e.target is None:
        txt(651,510,'Incarico   /   '+job,22,gold)
        txt(651,541,'Seleziona il nuovo reparto per verificare lo spostamento.',17)
        for k,name in enumerate(DEPTS):
            btn(647+233*(k%3),586+54*(k//3),222,46,name,'eng_target',k,e.heads[k]==i,18)
    else:
        k=e.target
        other=e.heads[k]
        txt(651,520,'Destinazione   /   '+DEPTS[k],22,gold)
        if other is None:msg='Il posto è vacante.'
        else:msg=e.people[other].name+' passerà a '+job+'.' if i in e.heads else e.people[other].name+' resterà senza reparto.'
        txt(651,574,msg,20,width=674)
        btn(650,650,279,55,'Annulla','eng_cancel')
        btn(951,650,391,55,'Conferma incarico','eng_confirm',active=True)
