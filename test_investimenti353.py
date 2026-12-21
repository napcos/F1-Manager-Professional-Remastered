from pathlib import Path
import tempfile,sys
from dataclasses import replace
from career import Career
from economy import DosRandom,rival_salary
import native,tecnica

with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    a.seed=183
    drivers=[replace(p,annual=100099) for p in a.eco.drivers]
    for team in (0,2,18):
        offers=native.rival_contracts(1,team,a.pairs,drivers)
        rng=DosRandom(1)
        assert len(offers)==36
        assert not set(map(str,a.pairs[team]))&offers.keys()
        for i in sorted(map(int,offers)):
            assert offers[str(i)]==[rival_salary(100099,rng),drivers[i].point,drivers[i].world]
    broken=[pair.copy() for pair in a.pairs]
    broken[0][0]=broken[1][0]
    try:native.rival_contracts(1,a.team,broken,drivers)
    except ValueError:pass
    else:raise AssertionError('Pilota duplicato')

    previous=None
    for m in range(13):
        work=[]
        _,_,rivals=native.technical(a.tables,a.seed,m,a.team,a.finance.levels,work=work)
        assert work[a.team]==[0]*9
        for t in range(12):
            if t==a.team:continue
            start,added,spent,left,*uses=work[t]
            assert 40<=start<=70 and added%18==0
            assert spent==sum(uses)==(18+a.finance.levels[t])*rivals[t][3]
            assert left==start+added-spent>=0
            if previous:
                assert left==previous[t][3]+added-previous[t][1]-(spent-previous[t][2])
        previous=work

    def click(cmd,n):
        a.render(1280,720)
        l,t,r,b,op=next(z for z in a.buttons if z[-1]==(cmd,n))
        assert native.hit(a.buttons,(l+r)/2,(t+b)/2)[-1]==op
        a.action(cmd,n)
    a.season.today=a.season.end
    a.cash.settle(a)
    tecnica.update(a)
    assert a.tech_work==work
    a.action('factory',0)
    click('department',5)
    click('rival_detail',0)
    assert a.rival_detail==0
    click('rival_detail',-1)
    assert a.rival_detail is None
    own=a.pair.copy()
    initial=a.cash.balance
    a.screen='calendar'
    a.action('new_year',1997)
    assert a.cash.balance==initial-a.history[-1]['fee']
    assert a.pair==own and all(str(i) not in a.pay for i in own)
    assert all(not row[2] for row in a.tech_work)
    for t,pair in enumerate(a.pairs):
        if t==a.team:continue
        assert tecnica.monthly_staff(a,t)[0]==sum(a.pay[str(i)][0]//12 for i in pair)
        for i in pair:assert a.eco.drivers[i].annual==a.pay[str(i)][0]
    snapshot=a.pay,a.tech_work
    a.refresh()
    a.start(0)
    assert snapshot==(a.pay,a.tech_work)
    print('Contratti IA, stipendi, investimenti mensili, cambio anno e ricarica OK')
