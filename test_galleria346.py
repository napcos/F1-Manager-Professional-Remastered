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
    from itertools import combinations
    from datetime import timedelta
    import weekend
    assert a.wind_angles==[30,30]
    click('wind_adjust',1)
    click('wind_adjust',2)
    assert a.wind_angles==[35,25] and not a.setups
    scores=prove.parts(a)
    for angles in ([0,0],[35,25],[45,45],[55,70],[90,90]):
        r=native.tunnel(a.lap_data,scores,*angles)
        run=native.laps(a.lap_data,a.team,a.pair[0],0,[*angles,*prove.BASE[2:]],scores)
        assert tuple(r[:2])==run[1:3]
    for width in (1280,1920,2560,3840):
        im=a.render(width,width*9//16)
        for (x,y,r,b,_),(X,Y,R,B,_) in combinations(a.buttons,2):
            assert r<=X or R<=x or b<=Y or B<=y
        if width==1280 and len(sys.argv)>2:im.resize((864,486)).save(sys.argv[2])
    click('wind_apply')
    click('wind_car')
    assert a.wind_angles==[30,30]
    click('wind_car')
    click('wind_gp',1)
    assert a.wind_angles==[30,30]
    click('wind_gp',-1)
    assert a.wind_angles==[35,25]
    assert a.season.today==day and not a.research
    who=a.engineers.heads[2]
    a.engineers.heads[2]=None
    click('wind_day')
    assert a.season.today==day and not a.research
    a.engineers.heads[2]=who
    initial=prove.parts(a)
    drag=prove.wind_gain(a)
    click('wind_day')
    k=prove.project(a,0)
    assert a.research=={k:[3,0]} and a.season.today==day+timedelta(days=1)
    a.refresh()
    a.start(0)
    assert a.research[k]==[3,0] and a.setups['0'][:2]==[35,25]
    w=weekend.prepare(a,0)
    assert drag>0 and a.drag[k]==drag
    assert w['rows'][0][8]==initial[0]+32*drag
    # La media ponderata della vettura viene arrotondata dopo ogni sessione.
    a.action("factory",0)
    click("department",3)
    click("wind_day")
    click("wind_day")
    assert a.drag[k]==3*drag
    after=native.tunnel(a.lap_data,prove.parts(a),35,25)
    before=native.tunnel(a.lap_data,initial,35,25)
    assert after[1]<before[1] and after[0]==before[0]
    assert w['rows'][0][2:4]==[35,25]
    ids=[1]+[0]*8
    for level,gain in enumerate([0,2,2,4,3,6]):
        assert native.wind_research(a.tables,level,ids*2,[0])==(gain,[gain])
    assert native.wind_research(a.tables,5,ids*2,[158])==(2,[160])
    assert native.wind_research(a.tables,5,ids+[2]+[0]*8,[0,4])==(6,[3,7])
    assert not native.develop(30,0,1,1)
    assert native.develop(42,0,1,1)==[42,2]
    assert not native.develop(160,0,1,0)
    assert native.develop(30,0,1,5)==[30,2]
    print('Galleria, assetto GP, esperienza condivisa, progettista e salvataggio OK')
