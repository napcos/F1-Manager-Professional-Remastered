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
    click('tactic')
    click('laps',1);click('laps',1)
    click('fuel',0);click('fuel',0)
    assert a.cargo['loaded']==[5,3] and a.cargo['requested']==[3,3]
    click('refuel',0)
    click('fuel',3)
    a.refresh();a.start(0)
    assert a.cargo['loaded']==[3,3] and a.cargo['requested']==[3,4]
    click('tactic');click('refuel',1)
    click('return_gp');click('gp_run')
    w=a.weekends['0']
    tank=w['reports']['0'][0]
    print(tank)
    assert tank[6:8]==[1,0] and tank[4]==0 and tank[5]>0
    assert tank[8]<5 and tank[9]==3
    click('calendar');click('tactic')
    click('laps',1);click('fuel',1);click('refuel',0)
    click('return_gp');click('gp_run',1)
    assert w['reports']['1'][0][8:]==[4,3]
    a.refresh();a.start(0)
    assert a.weekends['0']['reports']==w['reports']
print('Carico, autonomia, esaurimento e ripresa OK')
