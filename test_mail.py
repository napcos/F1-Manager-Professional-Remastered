from career import Career
from datetime import date
from pathlib import Path
from itertools import combinations
import tempfile,sys,json
with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    p=a.path
    m=a.mail
    s=a.season
    def load():
        a.refresh()
        a.start(next(i for i,row in enumerate(a.saves) if row[1]==p))
    def check():
        for w,h in [(1920,1080),(2560,1440),(3840,2160)]:
            a.render(w,h)
            for x,y,r,b,op in a.buttons:assert 0<=x<r<=w and 0<=y<b<=h
            for (x,y,r,b,_),(l,t,z,q,_) in combinations(a.buttons,2):
                assert r<=l or x>=z or b<=t or y>=q
    a.action('calendar',0)
    a.action('advance',0)
    assert a.screen=='mail' and m.count(s.today)==4
    assert m.inbox(s.today)[0].key=='prep0'
    check()
    a.back()
    check()
    a.action('advance',1)
    assert s.today==date(1997,2,28) and a.screen=='mail'
    load()
    a.action(*a.keyboard(16))
    assert m.pending(s.today)
    a.action(*a.keyboard(40))
    assert a.screen=='office' and m.count(s.today)==3
    load()
    assert not m.pending(s.today) and m.count(s.today)==3
    a.action('calendar',0)
    a.action('advance',0)
    assert s.today==date(1997,3,3)
    a.start()
    assert m.count(s.today)==1 and not m.read
    old=json.loads(p.read_text())
    old.pop('read_mail')
    old.pop('cash',None)  # Carriera precedente alla contabilità mensile
    old.update(version='0.3.0',date='1997-12-31')
    p.write_text(json.dumps(old))
    load()
    assert m.count(s.today)==1 and len(m.inbox(s.today))==51
    a.action('mail',0)
    a.action('mail_select',48)
    check()
    assert not any(cmd=='mail_select' and n>=51 for *_,(cmd,n) in a.buttons)
    print('Posta, priorità, blocco, letture e migrazione 0.3.0 OK')
