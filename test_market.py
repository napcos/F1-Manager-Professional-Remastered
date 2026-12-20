from career import Career
from pathlib import Path
from datetime import date
from itertools import combinations
import tempfile,sys,json
with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    path=a.path
    old=json.loads(path.read_text())
    old.pop('market')
    old.pop('cash',None)  # Carriera precedente alla contabilità mensile
    old.update(version='0.3.2',renewals={'4':[1,115,100,100]})
    path.write_text(json.dumps(old))
    def resume():
        a.refresh()
        a.start(next(i for i,row in enumerate(a.saves) if row[1]==path))
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n)
        a.action(cmd,n)
    resume()
    a.action('market',0)
    a.action('bid',0)
    assert not a.market.live and 4 in a.contracts.signed
    a.start()
    path=a.path
    a.action('manage',0)
    click('market')
    assert len(a.market.pool(a))==21
    click('market_group',1)
    assert len(a.market.pool(a))==36
    for w,h in [(1920,1080),(2560,1440),(3840,2160)]:
        a.render(w,h)
        for x,y,r,b,op in a.buttons:assert 0<=x<r<=w and 0<=y<b<=h
        for (x,y,r,b,_),(l,t,z,q,_) in combinations(a.buttons,2):
            assert r<=l or x>=z or b<=t or y>=q
    candidate=a.market.pick
    for _ in range(6):a.action('market_rate',1)
    click('bid')
    click('market_slot',1)
    click('market_group',1)
    a.action('bid',0)
    assert len(a.market.live)==1
    click('market_group',0)
    a.action('market_rate',-5)
    click('bid')
    click('withdraw')
    assert len(a.market.live)==1
    click('bid')
    resume()
    assert len(a.market.live)==2
    a.action('calendar',0)
    click('advance',0)
    assert a.screen=='mail' and a.season.today==date(1997,1,4)
    assert [r[4] for r in a.market.history]==['won','cancel','lost']
    click('mail_select',1)
    click('mail_market')
    click('market_sign')
    assert a.pair==[4,5]
    click('manage')
    click('swap')
    resume()
    assert a.pair==[5,4] and a.market.live[4][1]==candidate and a.market.live[4][4]=='signed'
    a.action('market',1)
    a.action('withdraw',0)
    assert a.market.live[4][4]=='signed'
    a.start()
    assert not a.market.history and not any(e.key.startswith('bid-') for e in a.mail.items)
    a.season.reset('1997-12-29')
    a.action('market',0)
    a.action('bid',0)
    assert not a.market.live
    print('Mercato, rivali, trattative simultanee e migrazione OK')
