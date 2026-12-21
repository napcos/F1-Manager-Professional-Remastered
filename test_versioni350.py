from pathlib import Path
import tempfile,sys
import native,production,prove,weekend
from career import Career

base=[80]*4
assert native.evolve(0,base,5,30,0,5,109)==([84,80,80,76],28,28,2500,2475)
assert not native.evolve(0,base,5,29,0,1,109)
assert not native.evolve(0,base,0,30,0,1,109)
for i in range(9):
    for priority in range(1,8):
        for level in range(1,6):
            for quota in (0,55,109):
                axes,used,cost,old,new=native.evolve(i,base,level,120,0,priority,quota)
                assert 0<cost<=used<=120 and old>=new
                assert native.part_mass(i,native.profile_code(axes,0,0))==new
                assert native.part_mass(i,native.profile_code(base,0,0))==old

with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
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
    initial=prove.parts(a)
    k=prove.project(a,0)
    a.research[k]=[60,0]
    click('department',2)
    for _ in range(3):click('priority')
    click('quota',55)
    axes,used,cost,old,new=prove.development(a,0)[3]
    assert new<old and cost<=30
    days,fee=production.design_quote(a,0,cost)
    money=a.cash.balance
    click('develop')
    a.action('develop',0)
    assert a.cash.balance==money-fee and a.research[k]==[60,used]
    assert (production.pending(a,0)-a.season.today).days==days
    a.refresh()
    a.start(0)
    assert a.design_axes[0]==axes and prove.parts(a)==initial
    while production.pending(a,0):a.mail.advance(a,1,direct=True)
    a.action('factory',0)
    produce()
    updated=prove.parts(a)
    assert updated[0]<=-100 and a.lot_axes==[[0,0],axes]
    args=a.lap_data,a.team,a.pair[0],0,prove.BASE
    before=native.laps(*args,initial)
    after=native.laps(*args,updated)
    assert round((after[4]-before[4])*1000)==native.part_mass(0,updated[0])-native.part_mass(0,initial[0])
    assert after[4]<before[4] and after[0]!=before[0]
    assert native.tunnel(a.lap_data,updated,30,30)[:2]==list(after[1:3])
    w=weekend.prepare(a,0)
    assert w['rows'][0][8]==updated[0]
    w['sessions'].append(native.weekend(a.lap_data,0,0,a.seed,w['rows']))
    weekend.restore({'0':w})
    a.refresh()
    a.start(0)
    assert prove.parts(a)==updated
    assert production.fit(a,0,1) and prove.parts(a)==initial
    print('945 evoluzioni, preventivo, massa, montaggio, GP e ripristino OK')
