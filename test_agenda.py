from career import Career
from pathlib import Path
import tempfile,sys,weekend
with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n)
        a.action(cmd,n)
    a.action('tick',0);a.action('tick',0);a.action('room',2);a.action('load_page',0)
    click('depart');click('arrive')
    for width,height in ((640,480),(1280,720),(1920,1080)):
        a.render(width,height)
        u=height/480
        for x,cmd in zip((160,263,379,482),('gp_sessions','tactic','boxes','return')):
            px=width/2+(x-320)*u
            assert [op for l,t,r,b,op in a.buttons if l<=px<r and t<=412*u<b]==[(cmd,0)]
    click('return')
    assert a.screen=='office' and a.cargo['away']
    a.action('room',2)
    assert a.screen=='ufficio_gp'
    a.engineers.heads[4]=None
    click('skip');click('skip',1)
    a.action('gp_run',5)
    assert not a.weekends
    click('gp_run')
    w=a.weekends['0']
    assert weekend.stage(w)==1 and 'fp2' not in w['tyre_history']
    click('calendar')
    click('gp_run',1)
    assert weekend.stage(w)==2 and w['tyre_history']['fp2']==[None,None]
    assert all(not r[1] for r in w['sessions'][0][-2:])
    click('calendar');click('boxes');click('setup');click('adjust',1);click('return');click('return_gp');click('gp_run',2)
    assert w['rows'][0][2]==35
    click('calendar')
    for _ in range(6):click('laps')
    if len(sys.argv)>2:a.render(1280,720).save(sys.argv[2])
    click('gp_run',3)
    best=[row[18] for row in w['rows']]
    assert min(best)>0 and weekend.remaining(w)==[6,0]
    a.refresh();a.start(0)
    w=a.weekends['0']
    assert weekend.remaining(w)==[6,0] and weekend.stage(w)==3
    click('calendar');click('gp_run',3)
    assert w['runs']==[[6,12],[6,0]]
    assert w['rows'][0][18]<=best[0] and [r[18] for r in w['rows'][1:]]==best[1:]
    click('calendar');click('gp_run',4);click('calendar');click('gp_run',5)
    assert len(weekend.tables(w))==6
print('Appuntamenti, salti, assetto, due uscite e ripresa OK')
