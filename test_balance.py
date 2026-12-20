import sys,tempfile
from pathlib import Path
from career import Career
from balance import accounts
from itertools import combinations
with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    a.cash.sign(a,max(range(85),key=lambda i:a.finance.quote(a.team,i)))
    for _ in range(2):a.action('tick',2)
    a.action(*a.keyboard(5))
    assert a.screen=='cash'
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),cmd
        a.action(cmd,n)
    for w,h in [(1280,720),(1920,1080),(2560,1440),(3840,2160),(1920,800)]:
        frame=a.render(w,h)
        for l,t,r,b,_ in a.buttons:assert 0<=l<r<=w and 0<=t<b<=h
        for (x,y,r,b,_),(X,Y,R,B,_) in combinations(a.buttons,2):
            assert r<=X or R<=x or b<=Y or B<=y
        if len(sys.argv)>2 and w==1920 and h==1080:frame.save(sys.argv[2])
    click('account_line',111)
    assert a.account_line==111
    click('monthly')
    click('cash_back')
    click('cash_ok')
    assert a.screen=='office'
    a.action('ledger',0)
    click('bank')
    assert a.screen=='bank'
    for m in (3,12):
        a.season.reset(f'1997-{m:02}-31')
        a.cash.settle(a)
        left,right=accounts(a)
        assert sum(v for _,_,v,_ in left)==sum(v for _,_,v,_ in right)
        assert left[-1][2]==max(0,-a.cash.balance)
print('Bilancio, controlli, surplus e deficit OK')
