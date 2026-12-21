from career import Career
from datetime import date,timedelta
from itertools import combinations
from pathlib import Path
import tempfile,sys
import native,cantieri,production,balance,partenza

with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n)
        a.action(cmd,n)
    def reload():
        a.refresh()
        a.start(0)
    def advance(day):
        while a.season.today<day:
            before=a.season.today
            a.mail.advance(a,3 if before in a.season.dates else 0,direct=True,target=day)
            assert before<a.season.today<=day
    def open_site():
        a.action('factory',0)
        click('department',7)
    a.seed=1997
    cantieri.restore(a,[])
    a.store()
    reload()
    assert a.facilities==[2,3,1,1,3]
    assert native.staff_range(2,4)==[12,32]
    assert a.site_limits==[4,4,4,4,5]
    assert a.build_quotes[0][1]==(8000000,241) and a.build_quotes[3][1]==(8000000,239)
    initial=a.cash.balance
    capacity=partenza.capacity(a)
    start=a.season.today
    open_site()
    for w in (1280,1920,2560,3840):
        im=a.render(w,w*9//16)
        for (x,y,r,b,_),(X,Y,R,B,_) in combinations(a.buttons,2):
            assert r<=X or R<=x or b<=Y or B<=y
        if w==1280 and len(sys.argv)>2:im.resize((864,486)).save(sys.argv[2])
    free=[j for j,(k,_) in enumerate(a.plots,1) if not k]
    click('site_order')
    click('site_cancel')
    a.action('site_yes',0)
    assert a.cash.balance==initial and not a.builds
    dates={}
    for slot,kind in zip(free,[2,4,5]):
        click('site_slot',slot)
        click('site_kind',kind)
        click('site_order')
        click('site_yes')
        a.action('site_yes',0)
        dates[kind]=start+timedelta(days=a.build_quotes[slot-1][kind-1][1])
    click('site_slot',free[3])
    a.action('site_order',0)
    assert not a.site_confirm and len(a.builds)==3
    assert a.cash.balance==initial-14000000 and partenza.capacity(a)==capacity
    assert a.finance.department_data[a.team][0]==1
    right=balance.accounts(a)[1]
    assert right[2][2]==14000000 and right[5][2]==0
    plots=a.plots.copy()
    reload()
    assert a.plots==plots and a.cash.spent==14000000
    advance(dates[5]-timedelta(days=1))
    assert partenza.capacity(a)==capacity
    advance(dates[5])
    assert partenza.capacity(a)==capacity+a.volumes[0]
    assert sum(e.key.startswith('site-') for e in a.mail.inbox(a.season.today))==1
    advance(dates[4])
    assert a.finance.department_data[a.team][0]==2
    advance(dates[2]-timedelta(days=1))
    a.resources=75
    a.part=5
    before=production.quote(a)
    advance(dates[2])
    assert a.finance.workforce[a.team][0]==4 and production.quote(a)[1]!=before[1]
    reload()
    assert a.facilities==[2,4,1,2,4]
    assert sum(e.key.startswith('site-') for e in a.mail.inbox(a.season.today))==3
    open_site()
    click('site_kind',2)
    assert cantieri.available(a)=='Limite di strutture raggiunto'
    try:native.facilities(a.source_laps,2,a.tables,a.seed,[(2,free[0],2),(1,free[0],1)])
    except ValueError:pass
    else:raise AssertionError('Doppia costruzione')
    # Un cantiere avviato a dicembre resta aperto a gennaio senza un secondo addebito.
    a.start()
    assert a.facilities==[2,3,1,1,3]
    a.season.today=date(1997,12,10)
    a.cash.initial=200000000
    a.cash.settle(a)
    open_site()
    click('site_kind',3)
    click('site_order')
    click('site_yes')
    slot=a.site_slot
    due=a.season.today+timedelta(days=a.plots[slot-1][1])
    a.season.today=a.season.end
    a.screen='calendar'
    a.action('new_year',1997)
    assert a.season.today==date(1998,1,1) and not a.cash.construction
    assert a.plots[slot-1]==(3,(due-a.season.today).days)
    advance(due)
    assert a.facilities[2]==2 and any(e.key==f'site-{slot}' for e in a.mail.inbox(due))
    print('Lotti, costi, consegne, trasporto, assemblaggio, produzione e riapertura OK')
