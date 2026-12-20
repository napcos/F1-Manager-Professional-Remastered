from career import Career
from pathlib import Path
from itertools import combinations
import tempfile,sys,json
with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    p=a.path
    old=json.loads(p.read_text())
    old.pop('renewals')
    old['manufacturing']['seed']=1997  # Formazione disponibile per il test di rinnovo.
    old.pop('cash',None)  # Carriera precedente alla contabilità mensile
    old.update(version='0.3.1',date='1997-10-31')
    p.write_text(json.dumps(old))
    def resume():
        a.refresh()
        a.start(next(i for i,s in enumerate(a.saves) if s[1]==p))
    resume()
    a.action('calendar',0)
    a.action('advance',1)
    a.action('mail',0)
    assert a.mail.inbox(a.season.today)[0].key.startswith('renew')
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(op==(cmd,n) for *_,op in a.buttons),cmd
        a.action(cmd,n)
    click('mail_renew')
    c=a.contracts
    i=c.driver
    oldcost=a.finance.project(a)
    for w,h in [(1920,1080),(2560,1440),(3840,2160)]:
        a.render(w,h)
        for x,y,r,b,op in a.buttons:assert 0<=x<r<=w and 0<=y<b<=h
        for (x,y,r,b,_),(l,t,z,q,_) in combinations(a.buttons,2):
            assert r<=l or x>=z or b<=t or y>=q
    click('terms',1)
    click('terms',-2)
    click('propose')
    assert c.stage=='counter'
    a.action('sign',0)
    assert not c.signed
    click('counter')
    click('propose')
    assert c.stage=='accepted'
    click('terms',3)
    assert c.stage=='draft'
    click('terms',4)
    click('propose')
    click('sign')
    assert c.signed[i]==c.terms and a.finance.project(a)==oldcost
    assert not any(e.key.startswith(f'renew-{i}-') for e in a.mail.items)
    click('details')
    click('manage')
    click('swap')
    resume()
    assert a.contracts.signed[i]==c.terms
    assert a.pair[0]==i
    a.action('manage',0)
    click('renew',0)
    assert a.contracts.stage=='signed'
    a.start()
    assert not a.contracts.signed
    for i in range(59):
        a.pair[0]=i
        a.contracts.open(a,0)
        for y in (1,2,3):
            a.contracts.terms=[y,50,50,50]
            a.contracts.action(a,'propose',0)
            a.contracts.action(a,'counter',0)
            assert a.contracts.accepted()
    print('Rinnovi 59 piloti, migrazione, firma e scambio OK')
