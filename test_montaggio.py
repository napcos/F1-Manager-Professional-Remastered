from career import Career
from pathlib import Path
from production import active,stock
from balance import accounts
import tempfile,sys
from itertools import combinations
with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n)
        a.action(cmd,n)
    def factory():
        a.action('factory',0)
        click('department',1)
    factory()
    click('part',7)
    click('material',5)
    click('set_resources',74)
    for _ in range(3):click('quantity',1)
    click('order')
    click('order_yes')
    click('department',4)
    import production as p
    assert not p.fit(a,7,1)
    click('office')
    a.action('tick',2)
    factory()
    click('department',4)
    balance=a.cash.balance
    click('cycle_unit',7)
    click('mount',2)
    assert a.fitted[0][7]==2 and stock(a)[7]==2
    click('vehicle',1)
    assert not p.fit(a,7,2) and not p.fit(a,0,1)
    click('mount',1)
    click('vehicle',2)
    click('mount',3)
    assert stock(a)[7]==0
    click('unmount',7)
    click('vehicle',0)
    click('mount',3)
    assert p.available(a,7)[0].id==2
    for w in (1280,1920,2560,3840):
        frame=a.render(w,w*9//16)
        for (x,y,r,b,_),(X,Y,R,B,_) in combinations(a.buttons,2):
            assert r<=X or R<=x or b<=Y or B<=y
        if w==1280 and len(sys.argv)>2:frame.resize((800,450)).save(sys.argv[2])
    a.refresh()
    a.start(0)
    assert [row[7] for row in a.fitted]==[3,1,0] and a.cash.balance==balance
    state=p.snapshot(a)
    state['fitted'][2][7]=3
    try:p.setup(a,state)
    except ValueError:pass
    else:raise AssertionError('Duplicato accettato')
    print('Montaggio, sostituzione, muletto, salvataggi e saldo OK')
