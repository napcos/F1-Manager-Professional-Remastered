from pathlib import Path
from datetime import date
import tempfile,sys
from career import Career
import forniture, native

with tempfile.TemporaryDirectory() as tmp:
    iso=Path(sys.argv[1])
    a=Career(iso,Path(tmp))
    a.team=2
    a.start()
    a.seed=1997
    a.season.today=date(1997,9,30)
    a.cash.settle(a)
    old=a.pair[0]
    target=a.pairs[1][0]
    a.market.open(a)
    a.market.select(a,target)
    a.market.percent=175
    a.market.action(a,'bid',0)
    assert a.market.next_grid is None
    a.screen='office'
    a.action('tick',1)
    assert a.season.today==date(1997,10,1)
    grid=a.market.next_grid
    assigned={i for t,p in enumerate(grid) if t!=a.team for i in p}
    assert len(assigned)==36 and not assigned.intersection([*a.pair,target])
    assert any(i in a.free for i in assigned)
    a=Career(iso,Path(tmp))
    a.start(0)
    assert grid==a.market.next_grid and a.market.live[old][4]=='pending'
    assert any(e.key=='rival-grid' for e in a.mail.items)
    a.action('market',1)
    a.market.open(a,1)
    locked=next(iter(assigned))
    a.market.select(a,locked)
    a.render(1280,720)
    assert not any(b[-1][0]=='bid' for b in a.buttons)
    a.action('bid',0)
    assert len(a.market.live)==1
    a.season.today=date(1997,10,3)
    a.market.resolve(a)
    assert a.market.live[old][4]=='won'
    a.market.open(a,0)
    a.action('market_sign',0)
    a.season.today=a.season.end
    a.screen='calendar'
    a.action('new_year',1997)
    assert a.pair[0]==target and a.pairs[1]==grid[1]
    assert a.market.next_grid is None and len(set(sum(a.pairs,[])))==38
    assert a.history[-1]['grid']==a.pairs
    start=a.finance.levels[7]
    a.weekends={str(n):dict(rows=[[7,1],[7,2]],sessions=[[],[],[[1],[2]]]) for n in range(5)}
    forniture.update(a)
    assert a.finance.levels[7]>start
    print('Ottobre, offerte pendenti, blocco firme, gennaio e livelli rivali OK')
