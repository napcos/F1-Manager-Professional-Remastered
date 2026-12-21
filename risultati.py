"""Consuntivi dei GP conclusi. Ogni registrazione appartiene a un solo GP."""
from dataclasses import replace
import native

def restore(a,state):
    a.progress=state.get('progress',{})
    for k,row in a.progress.items():
        i=int(k)
        if not 0<=i<59 or len(row)!=3 or any(type(v)!=int or not 0<=v<=100 for v in row):
            raise ValueError('Progressi pilota')
        apply(a,i,row)

def apply(a,i,row):
    a.eco.drivers[i]=replace(a.eco.drivers[i],experience=row[0],motivation=row[1],form=row[2])

def finish(a,gp):
    import ricambio,annata
    w=a.weekends[str(gp)]
    key=str(gp)
    if len(w['sessions'])!=3 or key in a.cash.prizes:return
    _,qual,race=w['sessions']
    owners={r[1]:r[0] for r in w['rows']}
    retired=w.get('retired',{})
    classified=[r[0] for r in race if str(r[0]) not in retired]
    points=dict(zip(classified,a.eco.points))
    income=sum(5000*(len(qual)-j+1) for j,r in enumerate(qual) if r[2] and owners[r[0]]==a.team)
    bonus=title=0
    updates={}
    for j,r in enumerate(race):
        i=r[0]
        team=owners[i]
        p=a.eco.drivers[i]
        own=team==a.team
        out=str(i) in retired
        score=points.get(i,0)
        updates[str(i)]=native.performance(a.seed^(a.season.today.year*65537+gp*59+i),
                                         score,out,a.finance.levels[team],own,p)
        if own and not out:
            income+=15000*(len(race)-j+1)
            bonus+=score*p.point
    champion=False
    if gp==16:
        standings=annata.results(a)
        best=max(v for _,v in standings['teams'])
        champion=best>0 and next(t for t,v in reversed(standings['teams']) if v==best)==a.team
        winner,total=max(standings['drivers'],key=lambda item:(item[1],item[0]))
        if total and owners.get(winner)==a.team:title=a.eco.drivers[winner].world
    earned=sum(v for i,v in points.items() if owners[i]==a.team)
    import meccanici
    meccanici.after_gp(a,gp,w)
    a.cash.staff_prizes[key]=a.engineers.bonuses(a,earned,champion)
    a.cash.prizes[key]=[a.season.dates[gp].month,income,bonus,title]
    a.cash.shop.finish(a,gp)
    import forniture
    forniture.check_promises(a,gp,earned)
    a.progress.update(updates)
    for k,row in updates.items():apply(a,int(k),row)
    ricambio.evolve(a)
