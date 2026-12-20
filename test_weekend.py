from career import Career
from pathlib import Path
import tempfile,sys,weekend,json
from itertools import combinations
with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start();a.seed=1997
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n,a.season.today)
        a.action(cmd,n)
    def reload():
        a.refresh()
        a.start(0)
        if a.screen=='office':a.action('calendar',0)
    a.action('calendar',0)
    for gp in range(17):
        for _ in range(4):
            if a.season.today==a.season.dates[gp]:break
            a.action('tick',0)
        assert a.season.today==a.season.dates[gp]
        if a.wear:
            import sinistri
            for key,t,car in sinistri.entries(a):
                if key in a.wear:sinistri.repair(a,key,t)
        if gp==0:click('departure',gp)
        else:a.action('departure',gp)
        assert a.screen=='rampa'
        a.action('load_page',0)
        a.action('depart',0)
        assert a.screen=='viaggio'
        a.action('arrive',0)
        for i in range(5):
            if i:a.action('calendar',0)
            a.action('gp_run',i)
        if not gp:
            click('gp_view',3)
            click('gp_stop',0)
            click('gp_stop',1)
            reload()
            assert a.screen=='weekend'
        w=weekend.entry(a,gp)
        assert len(w['sessions'])==2
        a.action('calendar',0)
        if not gp:click('gp_run',5)
        else:a.action('gp_run',5)
        practice,grid,result=w['sessions']
        assert len(practice)==len(grid)==24 and len(result)>=15
        assert grid==sorted(grid,key=lambda r:r[1])
        assert result[0][2]==a.tracks[gp][0],(gp,result[0],a.tracks[gp])
        assert all(r[6]==0 for r in result),gp
        assert {r[0] for r in result}=={r[0] for r in grid if r[2]}
        assert all(r[3]==next(t[17] for t in w['rows'] if t[1]==r[0]) and r[4]>0 for r in result if str(r[0]) not in w.get("retired",{}))
        if not gp:
            print('Melbourne',result[:3])
            for width in (1280,1920,2560,3840):
                im=a.render(width,width*9//16)
                for (x,y,u,b,_),(X,Y,U,B,_) in combinations(a.buttons,2):
                    assert u<=X or U<=x or b<=Y or B<=y
                if width==1280 and len(sys.argv)>2:im.resize((864,486)).save(sys.argv[2])
            click('gp_page',1)
            click('gp_view',0)
            click('gp_view',2)
        a.action('calendar',0)
        a.action('advance',3)
    reload()
    assert len(a.weekends)==17
    assert any(w.get('retired') for w in a.weekends.values())
    assert a.usage
    click('weekend',0)
    assert a.gp_view==5
    a.render(1280,720)
    assert not any(z[-1][0]=='gp_run' for z in a.buttons)
    import annata
    a.action('calendar',0)
    a.action('tick',0)
    current=annata.results(a)
    assert current['races']==17 and sum(v for _,v in current['teams'])==17*26
    rating=a.rating
    click('new_year',1997)
    reload()
    assert a.season.today.year==1998 and not a.weekends and a.rating==rating
    assert a.history[-1]['teams']==[list(r) for r in current['teams']]
    click('standings')
    click('year',-1)
    click('calendar')
    a.action('tick',0)
    assert a.season.today.year==1998 and a.season.today.month==2
print('17 GP, qualifiche, soste, rifornimenti e archivio OK')
