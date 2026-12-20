from pathlib import Path
from dataclasses import replace
from datetime import date
import sys,tempfile,struct
from career import Career
import risultati,weekend,balance,native

with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    a.seed=42
    i,j=a.pair
    driver=replace(a.eco.drivers[i],motivation=50,experience=50,form=50)
    for points,lo,hi in [(10,8,15),(6,4,10),(4,2,7),(1,1,4),(0,-6,-4)]:
        exp,mot,form=native.performance(42,points,False,6,True,driver)
        assert exp==52 and lo<=mot-50<=hi and 48<=form<=49
    assert native.performance(42,0,False,5,False,driver)==[52,50,50]
    assert 35<=native.performance(42,0,True,5,False,driver)[1]<=42
    a.season.today=a.season.dates[-1]
    a.cash.settle(a)
    w=weekend.prepare(a,16)
    ids=[r[1] for r in w['rows']]
    assert ids[:2]==a.pair
    qual=[[k,85000,1] for k in ids]
    race=[[k,1000,1,1,1,1,0] for k in ids]
    race[3],race[4]=race[4],race[3]  # Separa i due rivali per evitare il pari merito a 10.
    w.update(sessions=[qual,qual,race],retired={str(j):2000})
    a.weekends['16']=w
    start=a.cash.balance
    initial=a.morale.copy()
    p=a.eco.drivers[i]
    risultati.finish(a,16)
    income=5000*(25+24)+15000*25
    assert a.cash.prizes['16']==[10,income,10*p.point,p.world]
    rates=[a.finance.engineer_terms[h] for h in a.engineers.heads if h is not None]
    staff=sum(10*r[0]+r[1] for r in rates)
    assert a.cash.staff_prizes['16']==[sum(10*r[0] for r in rates),0,sum(r[1] for r in rates)]
    expected=start+income-10*p.point-p.world-staff
    assert a.cash.balance==expected
    progress=a.progress.copy()
    morale=a.morale.copy()
    assert morale!=initial and a.finance.workforce[a.team][1:3]==morale[3:5]
    a.store()
    a.refresh()
    a.start(0)
    risultati.finish(a,16)
    assert a.cash.balance==expected and a.progress==progress
    assert a.morale==morale
    assert struct.unpack_from('<I',a.lap_data,38404+i*568+176)[0]==progress[str(i)][0]
    left,right=balance.accounts(a)
    assert sum(x[2] for x in left)==sum(x[2] for x in right)
    a.season.today=date(1997,12,31)
    a.cash.settle(a)
    assert a.cash.net_row(12)[-1]==a.cash.balance
    a.screen='monthly'
    a.render(1280,720)
    a.screen='calendar'
    a.action('new_year',1997)
    assert a.progress==progress and not a.cash.prizes and a.history[-1]['closing']==a.cash.balance+a.history[-1]['fee']
    assert a.morale==morale
    print('Premi, ritiro, progressi, bilancio e riapertura OK')
