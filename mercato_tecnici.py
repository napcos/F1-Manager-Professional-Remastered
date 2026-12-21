"""Contratti dei tecnici. Scadenza inclusiva al 31 dicembre."""
from dataclasses import replace
import native
from economy import money

def setup(e,a,state):
    e.offer=None
    e.original_terms=getattr(e,'original_terms',a.finance.engineer_terms.copy())
    year=a.season.today.year
    e.book=[[p.team,p.role,max(1998,year) if p.team else 0,p.annual,*e.original_terms[i][:2],0,0]
            for i,p in enumerate(e.original)]
    e.future={}
    e.retired=set()
    e.stage=0
    e.blocked={}
    e.service=[max(0,year-1997)*bool(p.team) for p in e.original]
    e.joined={}
    e.modified=bool(state)
    if state:
        e.book=state['book']
        e.future={int(k):v for k,v in state['future'].items()}
        e.retired=set(state['retired'])
        e.stage=state['stage']
        e.blocked={int(k):v for k,v in state.get('blocked',{}).items()}
        if any(not 0<=k<76 or type(v)!=int or not 0<=v<=year*12+13 for k,v in e.blocked.items()):
            raise ValueError('Blocco trattativa')
        e.service=state['service']
        e.joined={int(k):v for k,v in state['joined'].items()}
        if (len(e.book)!=76 or len(e.service)!=76 or any(type(n)!=int or not 0<=n<=year-1997 for n in e.service)
            or any(not 0<=i<76 for i in [*e.future,*e.retired,*e.joined])
            or e.stage not in (0,9,10)):raise ValueError('Archivio personale')
        for r in [*e.book,*e.future.values()]:
            if len(r)==6:r.extend([0,0])
            if (len(r)!=8 or any(type(n)!=int or n<0 or n>2000000000 for n in r)
                or r[6]>9 or r[0]>19 or r[1]>5 or r[2]>year+4):raise ValueError('Contratto tecnico')
        slots=[tuple(row[:2]) for row in e.future.values()]
        if len(set(slots))!=len(slots):raise ValueError('Due contratti per un reparto')

def snapshot(e):
    return dict(blocked=e.blocked,book=e.book,future=e.future,retired=sorted(e.retired),stage=e.stage,
                service=e.service,joined=e.joined,heads=e.heads)

def update(e,a):
    day=a.season.today
    for i,p in enumerate(e.original):
        team,role,end,salary,bonus,title,_,_=e.book[i]
        month=e.original_terms[i][2]
        age=day.year-1997+int(day.month>=month)-int(month==1)
        worked=e.service[i]+int(bool(team) and e.joined.get(i,0)<month<=day.month and (month!=1 or day.year>1997))
        rating=native.engineer_level(a.seed^(i+1)*2654435761,True,worked,p.rating)
        e.people[i]=replace(p,team=team,role=role,annual=salary,age=p.age+age,
            months=max(0,(end-day.year)*12+13-day.month),rating=rating,
            experience=p.experience+worked,f1=p.f1+worked)
        a.finance.engineer_terms[i]=(bonus,title,month)

def events(e,a):
    day=a.season.today
    if day.month<9 or e.stage==10 or e.stage==day.month:return
    rows=[]
    for i,p in enumerate(e.people):
        future=e.future.get(i,[0,0])
        age=0 if e.stage else p.age-int(9<e.original_terms[i][2]<=day.month)
        role=e.heads.index(i)+1 if i in e.heads else p.role
        rows.append([p.team,role,p.months,age,*future[:2],int(i in e.retired)])
    result=native.staff_market(a.seed^day.year,e.team,rows)
    if not e.stage:
        for i,(retired,*_) in enumerate(result):
            if retired:e.retired.add(i)
        e.stage=9
        if day.month>=10:return events(e,a)
    if day.month>=10:
        for i,(_,dest,role,rate) in enumerate(result):
            if dest and i not in e.future and i not in e.retired:
                e.future[i]=[dest,role,day.year+1,e.book[i][3]*rate//100,*e.book[i][4:6],0,0]
        e.stage=10
    e.modified=True

def next_year(e,a):
    update(e,a)
    events(e,a)
    year=a.season.today.year
    book=[]
    for i,r in enumerate(e.book):
        if i in e.future:r=e.future[i]
        elif r[2]<=year:r=[0,r[1],0,*r[3:6],0,r[7]]
        book.append(r)
    heads=[None]*5
    for k,i in enumerate(e.heads):
        if i is not None and i not in e.future and book[i][0]==e.team:heads[k]=i
    for i,r in e.future.items():
        if r[0]==e.team:
            if heads[r[1]-1] is not None:raise ValueError('Reparto occupato')
            heads[r[1]-1]=i
    return dict(blocked=e.blocked,book=book,heads=heads,future={},stage=0,retired=sorted(e.retired),joined={},
                service=[p.experience-e.original[i].experience for i,p in enumerate(e.people)])

def terms(e,a,i):
    p=e.people[i]
    if i in e.retired:return 'Ritiro annunciato',None
    if i in e.future:
        t,_,end,*_=e.future[i]
        return f'Firmato con {a.teams[t-1]} fino al {end}',None
    day=a.season.today
    wait=native.wait_engineer(day.year,day.month,e.blocked.get(i,0))
    if wait:return ('Trattativa sospesa • riprova tra un mese' if wait==1 else 'Trattativa sospesa • riprova tra due mesi'),None
    if p.months>12:return 'Contratto vincolante per oltre 12 mesi',None
    role=e.heads.index(i)+1 if i in e.heads else p.role
    if not role:return 'Assegna prima un reparto',None
    occupant=e.heads[role-1]
    if any(v[:2]==[e.team,role] for v in e.future.values()):return 'Reparto già impegnato',None
    if occupant is not None and e.people[occupant].months>12:return 'Responsabile sotto contratto',None
    retained={j for j,x in enumerate(e.people) if x.team==e.team and x.months>12}
    booked={j for j,v in e.future.items() if v[0]==e.team}
    if len(retained|booked|{i})>5:return 'Organico completo a gennaio',None
    now=not p.team and occupant is None and sum(x.team==e.team for x in e.people)<5
    return ('Ingresso immediato' if now else f'Dal 1° gennaio {a.season.today.year+1}'),(role,now)

def penalty(p):
    return (p.annual//26*p.months//1000)*1000 or 150000

def action(e,a,cmd,n):
    i=e.selected
    if i is None:return
    p=e.people[i]
    label,target=terms(e,a,i)
    if cmd=='tech_cancel':e.offer=None
    elif cmd=='tech_fire' and p.team==e.team and i not in e.future:
        e.offer='fire'
    elif cmd=='tech_confirm_fire' and e.offer=='fire' and p.team==e.team and i not in e.future:
        a.cash.dismissals.append([a.season.today.isoformat(),penalty(p)])
        if i in e.heads:e.heads[e.heads.index(i)]=None
        e.service[i]=p.experience-e.original[i].experience
        e.book[i]=[0,p.role,0,*e.book[i][3:6],0,e.book[i][7]]
        e.filter=2
    elif cmd=='tech_open' and target:
        row=e.book[i]
        e.request=False
        e.profile=[a.finance.levels[a.team],a.finance.levels[p.team-1] if p.team else 0,
                   p.rating,p.experience,a.finance.head_traits[i],p.age]
        e.offer=native.negotiation([*row[3:6],1,*row[6:8],*([0]*7)],e.profile,0,a.seed+i)
    elif cmd=='tech_info' and isinstance(e.offer,list):
        e.request=not e.request
    elif cmd=='tech_adjust' and isinstance(e.offer,list) and 1<=abs(n)<=5:
        e.offer=native.negotiation(e.offer,e.profile,n,a.seed+i)
    elif cmd=='tech_bid' and target and isinstance(e.offer,list):
        e.offer=native.negotiation(e.offer,e.profile,6,a.seed+i)
        if e.offer[10]==5:
            day=a.season.today
            e.blocked[i]=native.wait_engineer(day.year,day.month,-1)
            e.modified=True
            a.store()
    elif cmd=='tech_sign' and target and isinstance(e.offer,list) and e.offer[10]==1:
        role,now=target
        r=[e.team,role,a.season.today.year+e.offer[3]-int(now),*e.offer[:3],*e.offer[4:6]]
        if now:
            e.book[i]=r
            e.joined[i]=a.season.today.month
            e.heads[role-1]=i
            e.filter=0
        else:e.future[i]=r
    else:return
    if cmd not in ('tech_sign','tech_confirm_fire'):return
    e.modified=True
    e.offer=None
    update(e,a)
    e.sync(a)
    e.page=e.pool().index(i)//7
    a.store()

def draw(e,a,btn,txt):
    i=e.selected
    p=e.people[i]
    gold='#ffcb62'
    label,target=terms(e,a,i)
    if e.offer=='fire':
        txt(651,520,'Penale di licenziamento   '+money(penalty(p)),21,gold)
        btn(650,639,290,48,'Annulla','tech_cancel')
        btn(950,639,390,48,'Conferma licenziamento','tech_confirm_fire')
    elif isinstance(e.offer,list):
        v=e.offer
        if e.request:
            txt(651,526,'Richiesta complessiva   '+money(v[5]),22,gold,670)
            txt(651,575,'Valore della tua offerta   '+money(v[11]),21,'white',670)
            txt(651,625,'Il valore include stipendio, premi e quote societarie.',17,gold,670)
            btn(650,682,690,45,'Indietro','tech_info')
            return
        reaction=v[10]
        for k,name in enumerate(('Stipendio','Per punto','Titolo','Stagioni','Quote')):
            x=641+358*(k%2);y=489+52*(k//2)
            txt(x+165,y+8,name,15,gold,300,'mm')
            if reaction not in (1,5):
                btn(x,y+14,58,35,'−','tech_adjust',-1-k)
                btn(x+274,y+14,58,35,'+','tech_adjust',1+k)
            txt(x+166,y+32,str(v[k]) if k==3 else str(v[k])+'%' if k==4 else money(v[k]),17,'white',202,'mm')
        btn(999,602,332,39,'Informazioni','tech_info')
        response=[label,'Accettata • '+label,'Quasi • migliora la proposta','Insufficiente • rilancia',
                  'Offerta molto bassa','Trattativa interrotta'][reaction]
        txt(651,663,response,18,gold,675)
        btn(650,692,290,45,'Chiudi' if reaction==5 else 'Annulla','tech_cancel')
        if reaction==1:btn(950,692,390,45,'Firma','tech_sign',active=True)
        elif reaction!=5:btn(950,692,390,45,'Fai offerta','tech_bid')
    else:
        if p.team!=e.team:txt(651,550,label,21,gold,width=670)
        elif not target:txt(647,569,label,15,gold,width=680)
        if target:btn(647,700,329,42,'Rinnovo' if p.team==e.team else 'Negoziati','tech_open')
        if p.team==e.team and i not in e.future:btn(1000,700,335,42,'Licenzia','tech_fire')
