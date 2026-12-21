from pathlib import Path
import sys,tempfile
import balance,native,production,prove
from career import Career

with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    # Fattore reparto 1 con due addetti di fascia 1.
    for slot in production.SLOTS:
        def quote(x,y,level=5):
            return native.design_quote(a.tables,slot,level,1,[2,0,0,0,0],x,y)
        base=quote(0,0)
        for x,y in [(20,0),(0,20),(20,20),(64,64)]:
            days,cost=quote(x,y)
            assert days>=base[0] and cost>base[1]
            assert quote(x,y,1)==(2*days,cost)
        if slot==1:assert quote(20,20)==(13,32600)
    def click(cmd,n=0):
        a.render(1280,720)
        l,t,r,b,op=next(z for z in a.buttons if z[-1]==(cmd,n))
        assert native.hit(a.buttons,(l+r)/2,(t+b)/2)[-1]==op
        a.action(cmd,n)
    def produce():
        click('department',1)
        if not a.production[0]:click('quantity',1)
        click('order')
        click('order_yes')
        for _ in range(a.orders[-1][-1]):a.mail.advance(a,1,direct=True)
        a.action('factory',0)
        click('department',4)
        click('mount',len(a.orders))
    a.action('factory',0)
    produce()
    original=prove.parts(a)
    click('department',2)
    before=a.cash.balance
    days0,cost0=production.design_quote(a,0)
    click('design_axis',20)
    click('design_axis',85)
    days,cost=production.design_quote(a,0)
    assert days>days0 and cost==32600>cost0 and a.cash.balance==before
    a.cash.initial-=before-cost+1
    a.action('revision',0)
    assert not a.cash.drawings and not production.pending(a,0)
    a.cash.initial+=before-cost+1
    click('revision')
    a.action('revision',0)
    assert a.cash.balance==before-cost and len(a.cash.drawings)==1
    assert (production.pending(a,0)-a.season.today).days==days
    assert prove.parts(a)==original
    a.refresh()
    a.start(0)
    assert a.design_axes[0]==[20,20] and a.cash.balance==before-cost
    left,right=balance.accounts(a)
    assert right[4][2]==cost and sum(r[2] for r in left)==sum(r[2] for r in right)
    while production.pending(a,0):a.mail.advance(a,1,direct=True)
    a.action('factory',0)
    produce()
    tuned=prove.parts(a)
    assert tuned[0]//1024==1320 and a.lot_axes==[[0,0],[20,20]]
    control=[v%1024 for v in tuned]
    import weekend
    assert weekend.prepare(a,0)['rows'][0][8:17]==tuned
    args=a.lap_data,a.team,a.pair[0],0,prove.BASE
    assert native.laps(*args,tuned)[0]!=native.laps(*args,control)[0]
    assert native.tunnel(a.lap_data,tuned,30,30)!=native.tunnel(a.lap_data,control,30,30)
    a.refresh()
    a.start(0)
    assert prove.parts(a)==tuned
    assert production.fit(a,0,1) and prove.parts(a)==original
    print('Preventivi ISO, fondi, bilancio, consegna, montaggio e ripristino OK')
