from datetime import date
from pathlib import Path
import tempfile,sys
import annata,forniture,production
from career import Career
with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    a.seed=39
    import tecnica
    tecnica.update(a)
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n)
        a.action(cmd,n)
    def reload():
        a.refresh()
        a.start(0)
    forniture.select(a,56)
    click('years',1)
    click('slot',6)
    click('bid')
    click('seal')
    click('sponsors')
    a.action('office',0)
    a.orders.append(['1997-01-01',0,1,20000,4])
    a.specs.append(None)
    a.lots.append(a.dimensions[0].copy())
    i,j=a.pair
    rival=a.pairs[1][0]
    wage=a.eco.drivers[i].annual
    a.contracts.signed[i]=[2,115,100,100]
    a.market.live[j]=[j,rival,120,'1997-01-03','signed']
    expected=None
    for y in range(1997,2001):
        a.season.today=date(y,12,31)
        a.cash.settle(a)
        a.market.october(a)
        expected=[r.copy() for r in a.market.next_grid]
        assert all(rival not in row for row in expected)
        money=a.cash.balance
        proposal=a.proposal
        a.action('calendar',0)
        click('new_year',y)
        assert a.season.today==date(y+1,1,1)
        reload()
        assert a.rules==proposal
        assert a.cash.balance==money-a.history[-1]['fee']
        assert a.pair==[i,rival] and all(a.pairs[t]==expected[t] for t in range(19) if t!=a.team)
        assert len(set(sum(a.pairs,[])))==38
        assert a.eco.drivers[i].annual==wage*115//100
        assert (i in a.contracts.signed)==(y==1997)
        assert ('6' in a.deals)==(y==1997)
        assert production.warehouse(a)[0].presente
        assert all(d.year==y+1 for d in a.season.dates)
        a.action('calendar',0)
        click('standings')
        click('year',-1)
        click('calendar')
        if y==1999:
            assert a.rules[0]>530
            a.season.today=date(2000,2,28)
            a.action('tick',1)
            reload()
            assert a.season.today==date(2000,2,29) and len(a.cash.rows)==2
    print('1997–2001, rinnovi, trasferimento, contratti, 29 febbraio, regolamenti e magazzino OK')
