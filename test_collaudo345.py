from career import Career
from pathlib import Path
import native,prove,tempfile,sys
with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),cmd
        a.action(cmd,n)
    a.action('factory',0)
    click('department',1)
    click('part',0)
    click('quantity',1)
    click('order')
    click('order_yes')
    click('office')
    a.action('tick',2)
    a.action('factory',0)
    click('department',4)
    click('mount',1)
    day=a.season.today
    click('department',3)
    click('department',6)
    from datetime import timedelta
    ids=sorted(a.free)[:4]
    a.driver_deals=[[3+i,ids[i],1997,1997,120000,0,0] for i in range(3)]
    a.driver_deals.append([3,ids[3],1998,1998,120000,0,0])
    a.driver_totals=native.driver_roster(1997,a.driver_deals)
    pair=a.pair.copy()
    assert prove.pilots(a)==[pair[0],*ids[:3]]
    click('test_run')
    for driver in ids[:3]:
        click('test_pilot')
        click('test_run')
        assert a.test_result[2] is None
        assert a.test_result[0]==native.laps(a.lap_data,a.team,driver,0,prove.BASE,prove.parts(a),native.profile(a.rivals[a.team]))
    assert not a.research and a.season.today==day
    click('test_car')
    click('test_day')
    assert not a.research and a.season.today==day
    click('test_car')
    a.wear['0/9']=0
    click('test_day')
    assert not a.research and a.season.today==day and a.test_result is None
    a.wear.clear()
    click('test_day')
    k=prove.project(a,0)
    assert a.research=={k:[3,0]} and a.season.today==day+timedelta(days=1)
    for _ in range(8):a.action('test_day',0)
    assert prove.development(a,0)==(k,27,0,None)
    click('test_day')
    assert a.season.today==day+timedelta(days=10)
    a.refresh()
    a.start(0)
    assert a.pair==pair and a.research=={k:[30,0]}
    a.action('factory',0)
    click('department',2)
    click('develop')
    assert a.designs[0]==[True,1,2] and a.specs[0][3]==[True,0,1]
    a.action('develop',0)
    assert a.research=={k:[30,30]}
    click('department',1)
    if not a.production[0]:click('quantity',1)
    import production
    due=production.pending(a,0)
    assert due and due>a.season.today
    click("order")
    assert not a.confirm_order
    a.refresh()
    a.start(0)
    assert production.pending(a,0)==due
    while a.season.today<due:a.mail.advance(a,1,direct=True)
    a.action("factory",0)
    click("department",1)
    click('order')
    click('order_yes')
    assert a.specs[-1][3]==[True,1,2]
    a.refresh()
    a.start(0)
    assert a.research=={k:[30,30]} and prove.project(a,1)!=k
    a.season.today=a.season.dates[0]
    a.action('factory',0)
    a.action('department',6)
    click('test_day')
    assert a.research=={k:[30,30]} and a.season.today==a.season.dates[0]
    count,after=native.track_test(0,50,[[1,159,150]]*9)
    assert count==9 and after==[[160,150]]*9
    assert native.develop(160,150,4)==[160,5]
    assert not native.develop(160,160,1)
    assert not native.develop(160,0,5)
    print('Collaudatori, accredito per progetto, evoluzione e produzione OK')
