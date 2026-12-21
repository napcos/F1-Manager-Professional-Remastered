from career import Career
from pathlib import Path
import tempfile,sys,json
from datetime import date
with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n)
        a.action(cmd,n)
    a.action('sponsors',0)
    click('sort_by',1)
    i=a.finance.selected
    click('plan')
    assert a.cash.sponsor is None
    click('sign_sponsor',i)
    click('sponsors')
    assert not a.cash.sponsor
    click('sign_sponsor',i)
    click('confirm_sponsor',i)
    assert a.cash.balance==15000000 and not a.cash.rows
    click('cash_back')
    click('office')
    click('tick',2)
    assert a.cash.rows==[[2083333,2124999,1341124,357498,13162629]],a.cash.rows
    a.refresh()
    a.start(0)
    assert len(a.cash.rows)==1
    click('tick',2)
    assert len(a.cash.rows)==2
    a.cash.settle(a)
    assert len(a.cash.rows)==2
    if len(sys.argv)>2:
        a.action('ledger',0)
        click('monthly')
        a.render(1920,1080).save(sys.argv[2])
        a.back()
        a.action('office',0)
    while a.season.today<date(1997,12,31):
        if a.season.today in a.season.dates:a.mail.advance(a,3)
        else:a.mail.advance(a,0,direct=True)
    assert len(a.cash.rows)==12 and sum(r[0] for r in a.cash.rows)==25000000
    assert a.cash.balance==40000000-12*(2124999+1341124+357498+97083)
    old=json.loads(a.path.read_text())
    old.pop('cash')
    a.path.write_text(json.dumps(old))
    a.refresh()
    a.start(0)
    assert not a.cash.rows and a.cash.balance==15000000
    a.start()
    assert a.cash.sponsor is None
    a.action('tick',2)
    assert a.cash.rows[0][0]==0
print('Cassa, sponsor, 12 chiusure, migrazione e separazione OK')
