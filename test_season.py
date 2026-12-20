from career import Career
from datetime import date
from pathlib import Path
import tempfile,sys,json
from itertools import combinations
with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    p=a.path
    old=json.loads(p.read_text())
    old.pop('date')
    old.pop('cash',None)  # Carriera precedente alla contabilità mensile
    old.update(version='0.2.9',production=[2]*8)
    p.write_text(json.dumps(old))
    def resume():
        a.refresh()
        a.start(next(i for i,s in enumerate(a.saves) if s[1]==p))
    resume()
    s=a.season
    assert s.today==date(1997,1,1) and a.production==[2]*8+[0]
    assert all(day.weekday()==0 for day in s.dates)
    assert s.dates[0]==date(1997,3,3) and s.dates[-1]==date(1997,10,20)
    def draw(w=1280,h=720):
        a.render(w,h)
        for l,y,r,b,op in a.buttons:assert 0<=l<r<=w and 0<=y<b<=h
        for (x,y,r,b,_),(l,t,z,q,_) in combinations(a.buttons,2):
            assert r<=l or x>=z or b<=t or y>=q
    def click(cmd,n):
        draw()
        assert any(op==(cmd,n) for *_,op in a.buttons)
        a.action(cmd,n)
    for room in range(2):
        a.room=room
        draw()
        assert any(z[-1]==('calendar',0) for z in a.desk.spots)
        click('calendar',0)
        click('show_gp',12)
        assert s.month==9 and s.today.month==1
        click('view_track',12)
        assert a.room==2 and a.track==12
    a.action(*a.keyboard(6))
    click('advance',2)
    click('advance',2)
    assert a.screen=='mail' and s.today==date(1997,2,28)
    click('mail_read',0)
    click('advance',1)
    for size in [(1920,1080),(2560,1440),(3840,2160)]:draw(*size)
    click('advance',2)
    resume()
    assert s.today==s.dates[0] and a.production==[2]*8+[0]
    a.action('calendar',0)
    for i,day in enumerate(s.dates):
        if i:
            a.action('advance',0)
            assert a.screen=='mail' and (day-s.today).days==3
            a.action('mail_read',0)
            a.action('advance',0)
        assert s.today==day and s.upcoming()==i
        for step in (0,1,2):
            a.action('advance',step)
            assert s.today==day
        click('departure',i)
        assert a.screen=='rampa'
        a.back()
        a.action('calendar',0)
        a.mail.advance(a,3)
    click('advance',0)
    assert s.today==date(1997,12,31)
    draw()
    assert not any(op[0]=='advance' for *_,op in a.buttons)
    a.start()
    assert s.today==date(1997,1,1)
    resume()
    assert s.today==date(1997,12,31)
    print('17 GP, data, fine anno e migrazione 0.2.9 OK')
