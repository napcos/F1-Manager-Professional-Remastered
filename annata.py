"""Archivio sportivo e apertura della stagione successiva."""
from dataclasses import replace
from datetime import date
import native, forniture, production

def results(a):
    teams={t:0 for t in [a.team]+[i for i in range(12) if i!=a.team][:11]}
    drivers={i:0 for t in teams for i in (a.pair if t==a.team else a.pairs[t])}
    races=0
    for w in a.weekends.values():
        if len(w['sessions'])!=3:continue
        races+=1
        owner={row[1]:row[0] for row in w['rows']}
        classified=[r[0] for r in w['sessions'][2] if str(r[0]) not in w.get('retired',{})]
        for i,p in zip(classified,a.eco.points):
            drivers[i]=drivers.get(i,0)+p
            t=owner[i]
            teams[t]=teams.get(t,0)+p
    def order(d):return sorted(d.items(),key=lambda x:-x[1])
    return dict(year=a.season.today.year,races=races,teams=order(teams),drivers=order(drivers))

def load(path,original):
    state=native.load(path)
    if not state.get('history'):return native.load(path,original)
    roster=state['roster']
    ids=[i for row in roster for i in row]
    if (len(roster)!=19 or any(len(row)!=2 for row in roster) or
        any(type(i)!=int or not 0<=i<59 for i in ids) or len(set(ids))!=38 or
        roster[state['team']]!=state['pair'] or
        [r['year'] for r in state['history']]!=list(range(1997,int(state['date'][:4])))):
        raise ValueError('Organico o archivio incoerente')
    return state

def restore(a,state):
    a.history=state.get('history',[])
    a.pairs=[pair.copy() for pair in state.get('roster',a.original_pairs)]
    a.free=set(range(59)).difference(*a.pairs)
    a.eco.drivers=a.original_drivers.copy()
    a.pay=state.get('pay',{})
    for k,values in a.pay.items():
        i=int(k)
        if not 0<=i<59 or len(values)!=3 or any(type(v)!=int or not 0<=v<10**12 for v in values):
            raise ValueError('Compenso pilota')
        a.eco.drivers[i]=replace(a.eco.drivers[i],annual=values[0],point=values[1],world=values[2])

def advance(a,year):
    s=a.season
    if s.today!=s.end or year!=s.today.year or year>=9999 or a.cargo:return
    a.cash.settle(a)
    forniture.update(a)
    import tecnica
    tecnica.update(a)
    report=results(a)
    points=dict(report['teams'])[a.team]
    rank=1+sum(v>points for _,v in report['teams'])
    fee=100000+(12-rank)*30000
    report.update(rating=a.rating,ratings=a.ratings,closing=a.cash.balance,fee=fee,balance=a.cash.balance-fee)
    first=date(year+1,1,1)
    import ricambio
    ricambio.evolve(a)
    if a.market.next_grid is None:ricambio.september(a)
    a.market.october(a)
    roster=[p.copy() for p in a.market.next_grid]
    roster[a.team]=a.pair.copy()
    pay=a.pay.copy()
    renew={}
    for slot,old in enumerate(a.pair):
        row=a.market.live.get(old)
        if row and row[4]=='signed':
            _,i,rate,_,_=row
            roster[a.team][slot]=i
            deal=next((r for r in a.driver_deals if r[1]==i and r[0]<=2),None)
            if deal:
                pay[str(i)]=deal[4:]
                if deal[3]>year+1:renew[i]=[deal[3]-year-1,100,100,100]
                continue
            rates=[rate,100,100]
        elif old in a.contracts.signed:
            i=old
            years,*rates=a.contracts.signed[i]
            if years>1:renew[i]=[years-1,100,100,100]
        else:continue
        p=a.eco.drivers[i]
        pay[str(i)]=[v*r//100 for v,r in zip((p.annual,p.point,p.world),rates)]
    # La griglia definitiva tiene già conto delle firme del giocatore.
    pay.update(native.rival_contracts(a.seed^(first.year*2654435761),a.team,roster,a.eco.drivers))
    deals=forniture.active(a.deals,first)
    m=production.snapshot(a)
    report['tech_months']=m.pop('tech_months')
    m['setups']={}
    m['dimensions']=[[min(x,y) for x,y in zip(row,cap)] for row,cap in zip(a.dimensions,a.proposal[1])]
    if '6' not in deals:m.pop('cover',None)
    state=a.snapshot()
    if a.promises:
        report['promises']=a.promises
        state['promises']={k:r for k,r in a.promises.items() if k in deals and r[3]<r[1]}
    state['supply_start']={k:forniture.used(a,int(k)) for k in ('2','11','12') if k in deals}
    if a.cash.shop.orders:state['merchandising']=a.cash.shop.rollover()
    if a.cash.loans:state['loans']=[row for row,_,_ in a.cash.active_loans()]
    if a.driver_deals:state['driver_deals']=[r for r in a.driver_deals if r[0]>=3 and r[3]>year]
    report['grid']=roster
    report["names"]=a.drivers.copy()
    for k in ('debuts','next_grid','cargo','weekends','tries','bid_year','cash'):state.pop(k,None)
    state.update(date=first.isoformat(),pair=roster[a.team],roster=roster,pay=pay,market=[],
                 renewals=renew,read_mail=[],forecast=None,manufacturing=m,deals=deals,history=a.history+[report])
    state['pending_retirements']=sorted(a.retiring)
    import mercato_tecnici
    state['technical_market']=mercato_tecnici.next_year(a.engineers,a)
    state['staff_changes']=[]
    native.save(a.path,state,roster)
    a.refresh()
    a.start(next(j for j,r in enumerate(a.saves) if r[1]==a.path))

def draw(a,btn,txt,d,rect):
    r=results(a) if a.board==len(a.history) else a.history[a.board]
    if a.board==len(a.history):r["names"]=a.drivers
    gold='#ffbd51'
    d.rectangle(rect(42,26,1356,755),fill='#192123',outline=gold)
    txt(80,76,f'MONDIALE {r["year"]}    /    {r["races"]} GP',30,gold)
    if a.board:btn(760,50,175,48,'Precedente','year',-1)
    if a.board<len(a.history):btn(955,50,175,48,'Successivo','year',1)
    btn(1150,50,204,48,'Calendario','calendar')
    txt(78,141,'COSTRUTTORI',22,gold)
    txt(735,141,'PILOTI',22,gold)
    for x,key,names in [(78,'teams',a.teams),(735,'drivers',a.drivers)]:
        for j,(i,v) in enumerate(r[key]):
            y=185+j*(39 if key=='teams' else 24)
            color=gold if (i==a.team if key=='teams' else i in a.pair) else 'white'
            txt(x,y,str(j+1),17,color)
            txt(x+48,y,names[i],18,color,430)
            txt(x+573,y,str(v),18,color,90,'rm')
    if 'fee' in r:txt(78,697,f'Iscrizione successiva   {r["fee"]:,}',20,gold)
