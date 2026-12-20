from career import Career
from pathlib import Path
import tempfile,sys,copy
import native,meccanici,production

assert native.mechanic_average(2,45000,1,46000)==45333
assert native.mechanic_average(1,100,1,101)==101
assert native.interested_mechanics(2,2,50000,50000,200,200)==60
assert native.interested_mechanics(2,2,49000,50000,200,199)==53
assert native.interested_mechanics(5,1,0,120000,20,20)==0

with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    def click(cmd,n=0):
        a.render(1280,720)
        l,t,r,b,_=next(item for item in a.buttons if item[-1]==(cmd,n))
        x,y=(l+r)/2,(t+b)/2
        assert [c for m,k,z,q,c in a.buttons if m<=x<z and k<=y<q]==[(cmd,n)]
        a.action(cmd,n)
    def reload():
        a.refresh()
        a.start(0)
    old=copy.deepcopy(a.crew)
    wages=a.cash.payments(a)[1]
    a.action('staff',0)
    click('crew_open',1)
    click('crew_grade',0)
    click('crew_step',3)
    click('crew_cancel')
    assert old==a.crew
    click('crew_open',1)
    click('crew_step',1)
    click('crew_step',2)
    click('crew_step',3)
    assert a.crew_edit[3]==1
    click('crew_ok')
    new=a.crew[5]
    assert new[0]==old[5][0]+1 and new[4]==old[5][4]-1
    assert a.finance.workforce[2][3]==new[0]
    assert a.cash.payments(a)[1]>wages and a.engineers.bonuses(a,2,False)[1]==2*new[0]*new[2]>0
    reload()
    assert a.crew[5]==new and a.cash.payments(a)[1]>wages
    a.action('staff',0)
    click('crew_open',1)
    click('crew_step',-3)
    click('crew_ok')
    assert a.crew[5][4]==old[5][4] and a.crew[5][0]==old[5][0]
    before=[production.quote(a) for a.part in range(9)]
    for j in range(5,10):
        meccanici.select(a,j)
        for _ in range(a.crew[j][0]):a.action('crew_step',-3)
        a.action('crew_ok',0)
    assert before!=[production.quote(a) for a.part in range(9)]
    delay=native.pit_delay(*a.engineers.pit_staff(a))
    for j in range(20,25):
        meccanici.select(a,j)
        for _ in range(a.crew[j][0]):a.action('crew_step',-3)
        a.action('crew_ok',0)
    assert native.pit_delay(*a.engineers.pit_staff(a))>delay
    saved=copy.deepcopy(a.crew)
    a.season.today=a.season.end
    a.screen='calendar'
    a.action('new_year',1997)
    reload()
    assert a.season.today.year==1998 and a.crew_month==12 and a.engineers.pit_staff(a)[1]==0
    assert [r[:3] for r in a.crew]==[r[:3] for r in saved]
    assert all(r[3]==r[4] and meccanici.RANGES[j%5][0]<=r[4]<=meccanici.RANGES[j%5][1] for j,r in enumerate(a.crew))
    jan=copy.deepcopy(a.crew)
    a.store()
    reload()
    assert a.crew==jan
    a.start()
    assert a.finance.staff[2][4][0]==sum(r[0] for r in old[20:])
    print('Meccanici, mercato, premi, fabbrica, box e cambio anno OK')
