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
    old.pop('staff_changes')
    old.pop('cash',None)  # Carriera precedente alla contabilità mensile
    old.update(version='0.3.3')
    path.write_text(json.dumps(old))
    def resume():
        a.refresh()
        a.start(next(i for i,row in enumerate(a.saves) if row[1]==path))
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n)
        a.action(cmd,n)
    resume()
    e=a.engineers
    a.action(*a.keyboard(12))
    assert a.screen=='engineers' and len(e.pool())==5
    for k,count in [(1,30),(2,76),(0,5)]:
        click('eng_filter',k)
        assert len(e.pool())==count
    before=e.heads.copy()
    pay=a.finance.engineer_pay(2)
    click('eng_pick',before[2])
    click('eng_target',1)
    for w in (1920,2560,3840):
        h=w*9//16
        a.render(w,h)
        for x,y,r,b,op in a.buttons:
            assert 0<=x<r<=w and 0<=y<b<=h,op
    click('eng_cancel')
    assert e.heads==before
    click('eng_target',1)
    click('eng_confirm')
    resume()
    assert e.heads[1:3]==before[2:0:-1] and len(e.changes)==1
    assert a.finance.staff[2][1][2]==e.people[before[2]].name
    assert pay==a.finance.engineer_pay(2)
    a.action('factory',0)
    click('engineers',1)
    click('engineer_back')
    assert a.screen=='factory'
    a.team=7
    a.start()
    assert not e.changes
    a.action(*a.keyboard(12))
    i=next(i for i in e.pool() if not e.people[i].role)
    pay=a.finance.engineer_pay(7)
    assert pay==sum(e.people[j].annual//12 for j in e.pool())
    click('eng_pick',i)
    k=e.heads.index(None)
    click('eng_target',k)
    click('eng_confirm')
    assert e.heads[k]==i and pay==a.finance.engineer_pay(7)
    a.team=18
    a.start()
    a.action(*a.keyboard(12))
    assert not e.pool()
    click('eng_filter',1)
    print('Ingegneri, incarichi, stipendi e migrazione OK')
