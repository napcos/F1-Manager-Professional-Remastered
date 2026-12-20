from career import Career
from pathlib import Path
import tempfile,sys
with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    f=a.finance
    assert len(f.sponsors)==85 and all(im.size==(50,50) and 1<=s<=5 for _,s,im in f.sponsors)
    assert f.contact==1500 and f.table[4]==[25000000,20000000,15000000,12000000]
    for team in range(19):
        assert len(f.staff[team])==5
        for i in range(85):
            mood=f.interest(team,i)
            assert 1<=mood<=5 and (f.quote(team,i)>0)==(mood<5)
    a.team=2
    a.start()
    old=a.path.read_bytes()
    def click(cmd,n=0):
        a.render(1280,720)
        l,t,r,b,_=next(item for item in a.buttons if item[-1]==(cmd,n))
        x,y=(l+r)/2,(t+b)/2
        assert [c for m,k,z,q,c in a.buttons if m<=x<z and k<=y<q]==[(cmd,n)]
        a.action(cmd,n)
    click('phone');click('sponsors')
    for s in range(3):
        click('sort_by',s)
        seen=set()
        for p in range(15):
            a.render(1280,720)
            seen.update(n for *_,(op,n) in a.buttons if op=='sponsor')
            a.action('turn',1)
        assert len(seen)==85
    click('sort_by',1)
    click('plan')
    click('staff')
    click('ledger')
    click('days',1)
    assert f.project(a)==(25000000,2124999,1341124,357498,1500)
    click('go_budget')
    click('months',1)
    click('ledger')
    assert a.screen=='ledger' and f.project(a)[2]==2682248
    click('clear_plan')
    assert f.planned is None and f.days==0
    assert a.path.read_bytes()==old
    for w,h in [(1280,720),(1280,800),(1920,1080),(3440,1440),(3840,2160)]:
        for page in ['office','sponsors','staff','ledger','bank']:
            a.screen=page
            a.render(w,h)
            for x,y,r,b,op in a.buttons:
                assert 0<=x<r<=w and 0<=y<b<=h,op
                assert [c for l,t,z,q,c in a.buttons if l<=(x+r)/2<z and t<=(y+b)/2<q]==[op],op
    print('Sponsor, personale e bilancio OK')
