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
    for w in (1280,1920,2560,3840):
        frame=a.render(w,w*9//16)
        for (x,y,r,b,_),(X,Y,R,B,_) in combinations(a.buttons,2):
            assert r<=X or R<=x or b<=Y or B<=y
        if w==1920 and len(sys.argv)>2:frame.save(sys.argv[2])
    click('order')
    click('dismiss')
    assert a.cash.balance==15000000
    click('order')
    click('order_yes')
    assert a.cash.balance==13767000 and active(a)
    click('quantity',1)
    click('order')
    assert not a.confirm_order
    click('office')
    for day in range(1,10):
        a.action('tick',1)
        assert stock(a)[7]==day//8
    a.refresh()
    a.start(0)
    assert a.cash.balance==13767000 and stock(a)[7]==1
    factory()
    click('inventory')
    click('dismiss')
    click('office')
    a.action('tick',2)
    a.refresh()
    a.start(0)
    assert stock(a)[7]==3 and not active(a)
    assert a.cash.balance==13767000-2124999-1341124-357498-97083
    left,right=accounts(a)
    assert sum(x[2] for x in left)==sum(x[2] for x in right)
    factory()
    a.production[5]=99
    click('part',5)
    click('order')
    assert not a.confirm_order
    a.start()
    assert not any(stock(a)) and not a.cash.spent
print('Addebito, consegne, magazzino, bilancio e salvataggio OK')
