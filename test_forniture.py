from pathlib import Path
import tempfile,sys
from career import Career
import forniture as f, native, sinistri

with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n)
        a.action(cmd,n)
    a.team=7
    a.start()
    a.action('sponsors',0)
    click('suppliers')
    assert [len(f.group(a,k)) for k in f.GROUPS]==[8,2,7,5]
    assert native.advertising(a.finance.ads,range(56),4,1,1,1)[1]==1000
    f.select(a,56)
    assert f.info(a)[1]==5
    a.action('seal',0)
    assert not a.deals
    w=dict(rows=[[7,1],[7,2]],sessions=[[],[],[[1],[2]]])
    a.weekends={str(j):w for j in range(17)}
    f.update(a)
    assert f.info(a)[1]<5
    print('17 doppiette',a.rating,a.finance.levels[7],f.info(a)[1])
    w['retired']={'1':2000,'2':3000}
    f.update(a)
    assert f.info(a)[1]==5
    print('17 doppi ritiri',a.rating,a.finance.levels[7])
    a.team=2
    a.start()
    a.action('sponsors',0)
    click('suppliers')
    for g in f.GROUPS:click('group',g)
    click('group',6)
    before=a.cash.balance
    for _ in range(5):click('bid')
    assert f.info(a)[-1] and a.cash.balance==before
    f.select(a,56)
    click('slot',6)
    click('bid')
    assert a.answer=='Accettata' and a.cash.balance==before
    click('slot',6)
    a.action('seal',0)
    assert not a.deals
    click('slot',6)
    click('bid')
    click('seal')
    assert a.cash.balance==before-6000 and a.cover==[100,15000000]
    assert sinistri.credit(a,9,50000)==50000
    a.cover[1]-=50000
    a.store()
    a.refresh()
    a.start(0)
    assert a.cover==[100,14950000] and a.cash.balance==before-6000
    assert a.lap_data!=a.base_laps and f.occupied(a)=={6:56}
    f.select(a,27)
    a.action('slot',6)
    assert not a.slots
    print('Contratti, spazi, cassa e ripristino OK')
    click("years",1)
    click("years",1)
    click("years",1)
    click("slot",7)
    click("bid")
    click("seal")
    assert a.deals["11"][2]==4
    a.refresh()
    a.start(0)
    f.select(a,58)
    assert a.partner==27 and f.expiry(a.deals["11"]).year==2001
    f.select(a,1)
    from datetime import date
    for years in range(1,5):
        d={'6':[56,1,years,[6],'1997-01-03']}
        assert f.active(d,date(1996+years,12,31))==d
        assert not f.active(d,date(1997+years,1,1))
    a.season.today=a.season.dates[0]
    a.action('bid',0)
    a.action('seal',0)
    assert '2' not in a.deals and '1' not in a.tries
    print('Vincoli di 1–4 anni e chiusura trattative OK')
