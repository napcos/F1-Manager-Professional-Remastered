from itertools import combinations
from pathlib import Path
import tempfile,sys
from career import Career
import partenza

with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n)
        a.action(cmd,n)
    def layout():
        for width,height in ((640,480),(1280,720),(1920,1080)):
            a.render(width,height)
            for x,y,r,b,op in a.buttons:
                assert 0<=x<r<=width and 0<=y<b<=height,op
            for (x,y,r,b,op),(X,Y,R,B,other) in combinations(a.buttons,2):
                assert r<=X or R<=x or b<=Y or B<=y,(op,other)
    a.action('tick',0);a.action('tick',0);a.action('room',2);a.action('load_page',0)
    click('depart');click('arrive');click('boxes')
    click('tactic');layout();click('boxes')
    layout()
    for pic in (22,49,67,80,90,91,92,102):
        def scene(team):
            return a.skin.team_scene(a.base_laps,team,pic,a.cargo['cars'])
        blue=scene(1)
        red=scene(2)
        assert red.tobytes()!=blue.tobytes()
        assert scene(1).tobytes()==blue.tobytes()
    for team in range(19):
        garage=a.skin.team_scene(a.base_laps,team,67,[True]*3)
        assert garage.size==(640,480)
    for team,channel in ((1,2),(2,0)):
        for pic,point in ((67,(173,60)),(49,(580,127))):
            pixel=a.skin.team_scene(a.base_laps,team,pic,[True]*3).getpixel(point)
            assert pixel[channel]>pixel[2-channel],(pic,point,pixel)
    click('setup')
    layout()
    click('route_gp');click('route_gp')
    click('adjust',1);click('adjust',2);click('adjust',5)
    from window import gear_position
    for width,height in ((640,480),(1280,720),(1920,1080)):
        a.render(width,height)
        assert gear_position(a.buttons,70,-1)==65
        assert gear_position(a.buttons,70,width)==129
        assert gear_position(a.buttons,47,-1,'brakes')==0
        assert gear_position(a.buttons,47,width,'brakes')==94
        for left,_,right,_,op in a.buttons:
            if op[0]=='gear':assert gear_position(a.buttons,op[1],(left+right)/2)==op[1]
    a.gear_preview=129
    a.render(1280,720)
    assert partenza.gears(a.cargo,0)==list(partenza.GEARS)
    assert partenza.mixture(a.cargo,0)==30
    a.gear_preview=None
    import os
    os.environ.update(SDL_VIDEODRIVER="dummy",SDL_VIDEO_DRIVER="dummy")
    import native,window,effects
    from unittest.mock import patch
    events=iter([(native.DOWN,353,149),(native.MOTION,340,181),(native.UP,335,180),
                 (native.DOWN,390,239),(native.MOTION,418,241),(native.UP,454,244),
                 (native.DOWN,355,149),(native.BLUR,0,0),(native.UP,360,149),(native.QUIT,0,0)])
    def read(e,t):
        e.kind,e.x,e.y=next(events)
        e.code=1
        return True
    with patch.object(native,'read',read),patch.object(effects,'Cursors'):
        window.run(a,640,480)
    assert partenza.gears(a.cargo,0)==[6,28,40,52,60]
    assert partenza.brakes(a.cargo,0)==94
    print('drag OK')
    click('gear',26)
    click('mix',0)
    assert partenza.mixture(a.cargo,0)==0
    click('mix',64)
    assert partenza.mixture(a.cargo,0)==64
    click('mix',45)
    click('brakes',64)
    assert partenza.gears(a.cargo,0)[0]==27
    click('save_setup');click('default_setup')
    assert partenza.brakes(a.cargo,0)==47
    assert a.setups['0'][:3]==[30,30,9]
    assert partenza.gears(a.cargo,0)==list(partenza.GEARS)
    assert partenza.mixture(a.cargo,0)==30
    click('load_setup');click('copy_setup',2)
    click('fuel',1);click('refuel')
    assert a.cargo['loaded']==[4,3]
    click('setup',2);click('adjust',1);click('return')
    click('service_gp');click('boxcar',2);click('assign',0)
    assert a.setups['0'][:3]==[40,25,10]
    assert partenza.settings(a,0)[:3]==[35,25,10]
    a.cargo['mix']['0']=a.cargo['saved_mix']['0']=65
    a.store()
    a.refresh();a.start(0)
    assert a.cargo['mix']['0']==a.cargo['saved_mix']['0']==64
    assert a.cargo['saved_setup']['0']==[35,25,10]
    assert partenza.seats(a)==[2,1]
    assert partenza.brakes(a.cargo,2)==64 and partenza.brakes(a.cargo,1)==47
    assert partenza.mixture(a.cargo,2)==45 and partenza.mixture(a.cargo,1)==30
    assert partenza.gears(a.cargo,2)[0]==27 and partenza.gears(a.cargo,1)[0]==15
    click('gp_run')
    assert a.weekends['0']['rows'][0][2:5]==[40,25,10]
print('Palette, garage, assetti, muletto, rifornimento e ripresa OK')
