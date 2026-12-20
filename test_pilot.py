from career import Career
from pathlib import Path
import tempfile,sys
from itertools import combinations
with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    a.action('manage',0)
    a.action(*a.keyboard(30))
    assert a.screen=='pilot' and a.person==4
    for w in [1280,1920,2560,3840]:
        a.render(w,w*9//16)
        for (x,y,r,b,_),(X,Y,R,B,_) in combinations(a.buttons,2):
            assert r<=X or R<=x or b<=Y or B<=y
    a.render(1920,1080).save(Path(t)/'preview.png')
    if len(sys.argv)>2:Path(sys.argv[2]).write_bytes((Path(t)/'preview.png').read_bytes())
    a.action(*a.keyboard(40))
    assert a.screen=='renew' and a.contracts.driver==4
    a.action('details',0)
    a.action('manage',0)
    a.action('pilot',1)
    for i in range(59):
        if a.person not in a.pair:
            a.action('seat',1)
            idx=a.person
            a.action('negotiate',0)
            assert a.screen=='market' and a.market.pick==idx and a.market.slot==1
            a.action('manage',0)
            a.action('pilot',1)
            a.action('browse_driver',idx-5)
        a.action('browse_driver',1)
    assert a.person==5
    a.back()
    assert a.screen=='drivers'
print('Schede e negoziati OK')
