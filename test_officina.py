from career import Career
from pathlib import Path
import tempfile,sys,weekend
with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n)
        a.action(cmd,n)
    import production,sinistri
    a.action('factory',0);click('department',1)
    click('quantity',1);click('quantity',1);click('order');click('order_yes')
    click('office');click('calendar')
    a.action('tick',0);a.action('tick',0)
    assert len(production.warehouse(a))==2
    unit=production.warehouse(a)[1]
    a.wear={'1':0,'2':0}
    a.store()
    def open_store():
        a.refresh();a.start(0)
        a.action('factory',0);click('department',1)
        click('inventory');click('service')
    open_store()
    assert a.wear=={'1':0,'2':0} and not a.scrapped
    click('discard',1);click('service_next',0)
    assert a.wear['1']==0
    cost=unit.prezzo*3//2
    before=a.cash.balance
    click('service_repair')
    assert a.cash.balance==before-cost and a.wear=={'2':0}
    open_store()
    assert a.cash.balance==before-cost
    click('discard',2);click('discard_yes',2)
    open_store()
    assert not a.wear and a.scrapped=={2} and production.active(a) is None
    assert [u.id for u in production.available(a,0)]==[1]
    assert production.stock(a)[0]==1
    assert not production.fit(a,0,2)
    a.cover=[50,30000]
    a.wear['0/9']=0
    gross=sinistri.quote(a,'0/9',9)[0]
    assert gross>0
    before=a.cash.balance
    sinistri.repair(a,'0/9',9)
    assert a.cash.balance==before-gross+min(gross,30000)//2
    print('Riparazione allo 0%, annullamento, scarto manuale, copertura e ripresa OK')
