"""Trattative e reputazione. Dati dell'edizione italiana 1.00."""
import struct
from datetime import date
import native
from balance import amount

GROUPS={6:'Motori',11:'Gomme',2:'Carburante',12:'Materiali'}

def update(a):
    # Ricalcolo dalle gare concluse, anche per salvataggi precedenti.
    f=a.finance
    ratings=f.initial_levels.copy()
    if a.history:
        last=a.history[-1]
        ratings=last.get('ratings',ratings).copy()
        ratings[a.team]=last['rating']
    if len(ratings)!=19 or any(type(v) not in (int,float) or not 1<=v<=12 for v in ratings):
        raise ValueError('Reputazione squadre')
    for gp,w in sorted(a.weekends.items(),key=lambda x:int(x[0])):
        if len(w['sessions'])!=3:continue
        order={r[0]:j for j,r in enumerate(w['sessions'][2],1)}
        teams={}
        for row in w['rows']:teams.setdefault(row[0],[]).append(row[1])
        for team,pair in teams.items():
            if len(pair)!=2:raise ValueError('Formazione di gara')
            retire=sum(1<<j for j,i in enumerate(pair) if str(i) in w.get('retired',{}))
            seed=a.seed+int(gp)+(0 if team==a.team else 31*(team+1))
            ratings[team]=native.reputation(ratings[team],*(order.get(i,0) for i in pair),retire,seed)
    a.ratings=ratings
    a.rating=ratings[a.team]
    f.levels[:]=[min(9,max(1,int(v+.5))) for v in ratings]

def terms(f,i,m):
    g,x,y,z,t=f.partners[i]
    if m==5:return 0,0
    if g==6:
        _,_,q,price,_=f.engines[i]
        return q*price*(100,50,20,0)[m-1]//100,q*price
    if g==11:return (1000000,500000,200000,0)[m-1],0
    return ((x,y,0,0) if g==2 else (z,t,0,0))[m-1],0

def engine(a,i,m):
    b=bytearray(a.base_laps)
    pos=len(b)-19*1212+a.team*1212
    struct.pack_into('<I',b,pos+68,a.finance.engines[i][0])
    struct.pack_into('<I',b,pos+336,4-m)
    a.lap_data=bytes(b)

def expiry(r):
    return date(date.fromisoformat(r[4]).year+r[2],1,1)

def active(deals,today):
    return {k:r for k,r in deals.items() if date.fromisoformat(r[4])<=today<expiry(r)}

def preseason(a):
    s=a.season
    return (s.today.year==s.dates[0].year and s.today<s.dates[0]
            and not a.weekends and not (a.cargo and a.cargo['away']))

def restore(a,data):
    update(a)
    today=a.season.today
    saved=data.get('deals',{})
    if not isinstance(saved,dict):raise ValueError('Contratti')
    for r in saved.values():
        if (type(r)!=list or len(r)!=5 or any(type(v)!=int for v in r[:3])
            or not 1<=r[2]<=4 or type(r[3])!=list or date.fromisoformat(r[4])>today):
            raise ValueError('Durata contratto')
    a.deals=active(saved,today)
    if '6' in saved and '6' not in a.deals:
        a.cover=[]
        a.lap_data=a.base_laps
    a.tries=data.get('tries',{}) if data.get('bid_year',1997)==today.year else {}
    f=a.finance
    used=set()
    for k,n in a.tries.items():
        if int(k) not in f.partners or type(n)!=int or not 1<=n<=5:raise ValueError('Tentativi')
    for k,r in a.deals.items():
        i,m,y,slots,stamp=r
        if (i not in f.partners or str(f.partners[i][0])!=k or not 1<=m<=4 or not 1<=y<=4
            or len(set(slots))!=len(slots) or used.intersection(slots)
            or any(type(j)!=int or not 0<=j<56 for j in slots)):raise ValueError('Fornitura')
        used.update(slots)
        if k=='6':engine(a,i,m)

    a.promises=data.get('promises',{})
    if type(a.promises)!=dict:raise ValueError('Promesse')
    for k,row in a.promises.items():
        if type(row)!=list or len(row)!=7 or any(type(v)!=int for v in row[:5]):
            raise ValueError('Promessa')
        i,races,points,done,earned,signed,last=row
        if (i not in f.partners or str(f.partners[i][0])!=k or
            not 1<=races<=17 or not 1<=points<=16*races or
            not native.promise_interest(f.sponsors[i][1],5,races,points) or
            not 0<=done<=races or not 0<=earned<=16*done or
            type(signed)!=str or date.fromisoformat(signed)>today or
            (done==0 and last is not None) or
            (done and (type(last)!=str or not date.fromisoformat(signed)<=date.fromisoformat(last)<=today))):
            raise ValueError('Obiettivo fornitore')
        deal=a.deals.get(k)
        if outcome(row)<0:
            if deal or date.fromisoformat(last).year!=today.year:raise ValueError('Contratto risolto')
        elif not deal or deal[0]!=i or deal[4]!=signed:
            raise ValueError('Contratto promessa')
        if outcome(row)<0:notify(a,k,row)

def outcome(row):
    return native.promise_result(*row[1:5])

def notify(a,k,row):
    from messages import Notice
    i,races,target,done,earned,_,last=row
    lines=(f'{GROUPS[int(k)]}   •   {done} GP disputati',
           f'Punti costruttori ottenuti {earned} su {target} promessi.',
           'Fornitura sospesa e spazi pubblicitari liberati.')
    if k=='6':lines+=('Ritirate le scorte di motori del fornitore.',)
    a.mail.items.append(Notice(date.fromisoformat(last),'promise-'+k,
        'Contratto risolto',a.finance.sponsors[i][0],lines))
    a.mail.items.sort(key=lambda e:e.day)

def check_promises(a,gp,earned):
    # risultati.finish registra una sola volta i punti di ciascun GP.
    for k,row in a.promises.items():
        if outcome(row):continue
        row[3]+=1
        row[4]+=earned
        row[6]=a.season.dates[gp].isoformat()
        result=outcome(row)
        if not result:continue
        if result<0:
            del a.deals[k]
            a.supply_start.pop(k,None)
            if k=='6':
                model=a.finance.engines[row[0]][0]
                a.spare_engines=[r for r in a.spare_engines if r[0]!=model]
                a.cover=[]
                a.lap_data=a.base_laps
            notify(a,k,row)

def select(a,i):
    a.screen='supplier'
    a.promise=None
    a.promise_edit=None
    a.partner=a.deals.get(str(a.finance.partners[i][0]),[i])[0]
    a.slots=set()
    a.years=1
    a.answer=''

def group(a,g):
    return [i for i,v in a.finance.partners.items() if v[0]==g]

def occupied(a):
    return {j:r[0] for r in a.deals.values() for j in r[3]}

def info(a):
    f,i=a.finance,a.partner
    g=f.partners[i][0]
    m=f.interest(a.team,i)
    if a.promise:m=native.promise_interest(f.sponsors[i][1],m,*a.promise)
    failed=a.promises.get(str(g))
    if failed and failed[0]==i and outcome(failed)<0:m=5
    if str(g) in a.deals:
        m=a.deals[str(g)][1]
    target,base=terms(f,i,m)
    signed=a.deals.get(str(g))
    count=a.tries.get(str(i),0)
    if signed:msg=f.sponsors[signed[0]][0]+'   •   fino al 31/12/'+str(expiry(signed).year-1)
    elif failed and failed[0]==i and outcome(failed)<0:msg='Contratto risolto per obiettivo mancato'
    elif not preseason(a):msg='Trattative chiuse fino a gennaio'
    elif a.cash.sponsor and a.cash.sponsor[0]==i:msg='Sponsor già sotto contratto'
    elif m==5:msg='Il fornitore rifiuta il contatto'
    elif count>=5 and a.answer!='Accettata':msg='Trattativa chiusa'
    else:msg=''
    return g,m,target,base,count,msg

def action(a,cmd,n):
    g,m,target,base,count,msg=info(a)
    f,i=a.finance,a.partner
    if cmd=='sponsors':a.screen='sponsors';return
    if cmd=='group' and n in GROUPS:
        select(a,a.deals[str(n)][0] if str(n) in a.deals else group(a,n)[0]);return
    if cmd=='partner' and str(g) not in a.deals:
        ids=group(a,g)
        select(a,ids[(ids.index(i)+n)%len(ids)]);return
    if a.promise_edit is not None:
        races,points=a.promise_edit
        if cmd=='promise_cancel':a.promise_edit=None
        elif cmd in ('promise_apply','promise_clear'):
            a.promise=a.promise_edit if cmd=='promise_apply' else None
            a.promise_edit=None
            a.answer=''
            if not info(a)[2]:a.slots.clear()
        elif cmd in ('promise_races','promise_points'):
            if cmd=='promise_races':races=min(17,max(1,races+n))
            else:points+=n
            a.promise_edit=[races,max(races*max(1,f.sponsors[i][1]-1),min(16*races,points))]
        return
    if cmd=='promise_open' and can_promise(a,g,count):
        a.promise_edit=list(a.promise or (1,max(1,f.sponsors[i][1]-1)))
        return
    if msg:return
    if cmd=='slot' and target and 0<=n<56 and n not in occupied(a):
        a.slots.symmetric_difference_update([n])
        a.answer=''
    elif cmd=='years':
        a.years=max(1,min(4,a.years+n))
        a.answer=''
    elif cmd=='bid' and target and count<5:
        grade=native.advertising(f.ads,a.slots,f.levels[a.team],target,m,a.years)[0]
        a.answer='Accettata' if grade<=3 else 'Respinta'
        a.tries[str(i)]=count+1
        a.store()
    elif cmd=='seal' and (not target or a.answer=='Accettata'):
        stamp=a.season.today.isoformat()
        a.deals[str(g)]=[i,m,a.years,sorted(a.slots),stamp]
        if a.promise:a.promises[str(g)]=[i,*a.promise,0,0,stamp,None]
        a.cash.fees.append([stamp,f.fee])
        if g==6:
            engine(a,i,m)
            a.cover=[(100,50,20,0)[m-1],base if m<=2 else 0]
        a.answer=''
        a.store()

def can_promise(a,g,count):
    return (str(g) not in a.deals and preseason(a) and count<5
            and not (a.cash.sponsor and a.cash.sponsor[0]==a.partner))

def draw(a,btn,txt,d,rect,out):
    f,i=a.finance,a.partner
    g,m,target,base,count,msg=info(a)
    gold='#ffbd56'
    d.rectangle(rect(32,22,1376,760),fill='#171e21',outline='#ab9470')
    txt(65,65,'FORNITORI',31,gold)
    txt(1370,65,f'Livello squadra   {f.levels[a.team]} / 9',22,anchor='rm')
    for j,(k,label) in enumerate(GROUPS.items()):
        btn(62+332*j,105,317,49,label,'group',k,k==g)
    if str(g) not in a.deals:btn(65,185,80,54,'<','partner',-1)
    if str(g) not in a.deals:btn(495,185,80,54,'>','partner',1)
    txt(320,210,f.sponsors[i][0],26,gold,325,'mm')
    txt(65,278,'Classe   '+'★'*f.sponsors[i][1],22,gold)
    txt(65,318,'Interesse   '+['Molto alto','Alto','Medio','Basso','Nullo'][m-1],22)
    if g==6 and m!=5:
        _,name,q,p,_=f.engines[i]
        txt(65,357,f'{name}   •   {q} × {amount(p)}',19,width=520)
        txt(65,391,'Sconto nominale   '+str((100,50,20,0)[m-1])+'%',19)
    if a.promise_edit is not None:
        races,points=a.promise_edit
        stars=f.sponsors[i][1]
        proposed=native.promise_interest(stars,f.interest(a.team,i),races,points)
        txt(615,197,'PROMESSE',25,gold)
        txt(615,245,'Obiettivo nel campionato costruttori',22)
        for j,(label,cmd,value) in enumerate([('Prossime gare','promise_races',races),
                                               ('Punti da ottenere','promise_points',points)]):
            y=310+j*78
            txt(615,y,label,21)
            btn(965,y-25,75,50,'−',cmd,-1)
            txt(1110,y,str(value),26,anchor='mm')
            btn(1180,y-25,75,50,'+',cmd,1)
        btn(873,363,75,50,'−10','promise_points',-10)
        btn(1272,363,75,50,'+10','promise_points',10)
        txt(615,448,f'Intervallo consentito   {races*max(1,stars-1)} – {16*races} punti',19)
        txt(615,498,'Nuovo interesse   '+['Molto alto','Alto','Medio','Basso','Nullo'][proposed-1],22,gold)
        txt(615,551,'Se manchi l’obiettivo, il fornitore interrompe il contratto.',19,width=740)
        txt(615,580,'La promessa diventa vincolante alla firma.',19)
        btn(615,634,235,54,'Annulla','promise_cancel')
        btn(865,634,235,54,'Rimuovi','promise_clear')
        btn(1115,634,235,54,'Conferma','promise_apply',active=True)
        return
    if can_promise(a,g,count):
        label='Promesse' if not a.promise else f'Promessa   {a.promise[1]} punti in {a.promise[0]} GP'
        btn(402,711,450,49,label,'promise_open',active=bool(a.promise),sz=19)
    row=a.promises.get(str(g))
    if row and row[0]==i:
        status={0:'In corso',1:'Mantenuta',-1:'Mancata'}[outcome(row)]
        txt(393,735,f'Promessa   {status}   •   GP {row[3]}/{row[1]}   •   Punti {row[4]}/{row[2]}',19,gold,width=605)
    used=occupied(a)
    grade,weight,value=native.advertising(f.ads,a.slots,f.levels[a.team],target,m,a.years)
    txt(615,197,'SPAZI PUBBLICITARI',23,gold)
    txt(1365,197,'Logo fisso = spazio già assegnato',17,anchor='rm')
    for j,k in enumerate(f.ads[:56]):
        x,y=613+j%8*95,230+j//8*68
        b=rect(x,y,89,61)
        d.rectangle(b,fill='#254e44' if j in a.slots else '#35393d',outline=gold if j in a.slots else '#60686b')
        if j in used or j in a.slots:
            l,t,r,h=rect(x+21,y+6,47,47)
            out.paste(f.sponsors[used.get(j,i)][2].resize((r-l,h-t)),(l,t))
            if j in used:txt(x+4,y+12,'●',11,gold)
        else:
            txt(x+44,y+18,'★'*k,13,gold,84,'mm')
            price=f.ads[56+5*(min(5,max(1,f.levels[a.team]-2))-1)+k-1]
            txt(x+44,y+43,amount(price),14,'white',84,'mm')
        if not msg and target and j not in used:a.buttons.append((*b,('slot',j)))
    if msg:
        txt(65,470,msg,23,gold,520)
        if str(g) in a.deals:
            r=a.deals[str(g)]
            txt(65,515,f'Durata in stagioni   {r[2]}     •     Spazi   {len(r[3])}',20)
            txt(65,559,'Nuove trattative dal 01/01/'+str(expiry(r).year),20)
            if g in (6,11,2,12):
                rate,limit=coverage(a,g)
                credit=amount(limit) if limit>=0 else 'senza limite' if rate else 'nessuno'
                txt(65,605,f'Copertura {rate}%   •   Residuo {credit}',19,gold,510)
                txt(65,645,'Spesa stagionale   '+amount(a.cash.supplies_paid(g)),19,width=510)
    else:
        txt(65,438,'Richiesta   '+amount(target)+'   /   Offerta   '+amount(value),20,width=525)
        d.rectangle(rect(65,465,500,12),fill='#555555')
        if target:d.rectangle(rect(65,465,min(500,250*value/target),12),fill=gold)
        txt(65,510,f'Spazi   {weight/10:g}%     Tentativi   {count}/5     '+a.answer,20,gold,520)
        btn(65,548,85,47,'−','years',-1)
        txt(261,572,f'{a.years} stag.  •  fine {a.season.today.year+a.years-1}',18,anchor='mm')
        btn(380,548,85,47,'+','years',1)
        if target and count<5:btn(65,628,235,54,'Fai offerta','bid')
        if not target or a.answer=='Accettata':btn(318,628,250,54,'Firma   '+amount(f.fee),'seal',active=True)
    btn(65,711,300,49,'Indietro','sponsors')
    txt(1365,735,'Cassa   '+amount(a.cash.balance),20,gold,340,'rm')

def coverage(a,group):
    deal=a.deals.get(str(group))
    if group==6 and a.cover:
        rate,remaining=a.cover
        return rate,-1 if rate==20 else remaining
    if not deal:return 0,0
    i,m=deal[:2]
    if m>=3:return (20 if m==3 else 0),-1
    if group==11:rate,limit=(100 if m==1 else 50),1000000
    elif group in (2,12):rate,limit=100,terms(a.finance,i,m)[0]
    else:return 0,0
    return rate,max(0,limit-used(a,group))

def used(a,group):
    # Le spese precedenti alla firma, anche nello stesso giorno, sono a prezzo pieno.
    return a.supply_start.get(str(group),0)+sum(gross for _,g,gross,paid,_ in a.cash.supplies
                                                if g==group and (g!=12 or paid<gross))

def net(a,group,gross):
    return gross-native.supplier_credit(gross,*coverage(a,group))

def record(a,group,gross,gp=-1):
    cost=net(a,group,gross)
    a.cash.supplies.append([a.season.today.isoformat(),group,gross,cost,gp])
    if group==6 and a.cover and a.cover[0]!=20:
        a.cover[1]=max(0,a.cover[1]-gross)

def travel_quote(a):
    gp=a.cargo['gp']
    tyres=sum(sum(pair)*price for pair,price in zip(zip(*a.cargo['tyres']),a.finance.tyre_prices))
    fuel=native.fuel_quote(a.seed,a.season.today.year,gp,a.tracks[gp][0])
    return [(g,gross,net(a,g,gross)) for g,gross in ((11,tyres),(2,fuel))]

def depart(a):
    gp=a.cargo['gp']
    if any(row[1] in (2,11) and row[4]==gp for row in a.cash.supplies):return
    for g,gross,_ in travel_quote(a):record(a,g,gross,gp)
