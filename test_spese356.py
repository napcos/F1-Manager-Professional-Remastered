from pathlib import Path
import tempfile,sys
from career import Career
import balance,forniture as f,native,sinistri,partenza

with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()

    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n)
        a.action(cmd,n)

    def reload():
        a.refresh()
        a.start(0)
        left,right=balance.accounts(a)
        assert sum(r[2] for r in left)==sum(r[2] for r in right)
        for label,g in [('Motori',6),('Gomme',11),('Carburante',2)]:
            assert next(r[2] for r in right if r[1]==label)==a.cash.supplies_paid(g)

    assert a.finance.tyre_prices==[8000]*5
    assert native.supplier_credit(10000,50,3000)==1500
    assert native.supplier_credit(10000,20,-1)==2000
    assert native.supplier_credit(10000,100,0)==0
    a.deals={'6':[56,3,1,[],'1997-01-01'],'11':[27,2,2,[7],'1997-01-01'],
             '2':[1,3,1,[],'1997-01-01']}
    a.cover=[20,0]
    a.store()
    reload()
    a.wear['0/9']=0
    a.usage['0/9']=30
    a.action('factory',0)
    click('department',1)
    click('inventory')
    click('service')
    click('service_engines')
    before=a.cash.balance
    click('service_buy')
    assert a.cash.balance==before
    click('service_buy')
    assert a.cash.balance==before-248000
    click('service_install',0)
    assert a.spare_engines==[[9,0,30]] and sinistri.condition(a,'0/9')==100
    click('service_restore')
    assert a.cash.balance==before-372000
    reload()
    assert a.spare_engines==[[9,-1,0]] and a.cash.supplies_paid(6)==372000
    assert not a.cash.repairs
    a.action('tick',0)
    a.action('tick',0)
    a.action('room',2)
    a.action('load_page',0)
    assert not partenza.ready(a)
    before=a.cash.balance
    tyres,fuel=f.travel_quote(a)
    assert tyres==(11,160000,80000)
    assert 39200<=fuel[1]<=47200 and fuel[2]==fuel[1]*4//5
    click('load_page',1)
    click('tyre',9)
    assert f.travel_quote(a)[0][2]==84000 and a.cash.balance==before
    click('tyre',8)
    click('depart')
    assert a.cash.balance==before-80000-fuel[2]
    f.depart(a)
    reload()
    assert a.cash.balance==before-80000-fuel[2] and f.coverage(a,11)==(50,840000)
    assert f.travel_quote(a)[1]==fuel
    a.cargo=None
    a.season.today=a.season.end
    a.cash.settle(a)
    assert a.cash.net_row(12)[-1]==a.cash.balance
    closing=a.cash.balance
    a.screen='calendar'
    a.action('new_year',1997)
    reload()
    assert not a.cash.supplies and a.cash.balance==closing-a.history[-1]['fee']
    assert f.coverage(a,11)==(50,840000) and f.coverage(a,2)==(0,0)
    assert not a.cover and a.spare_engines==[[9,-1,0]]
    print('Forniture, credito, scorta, sostituzione, trasferta e riporto OK')
