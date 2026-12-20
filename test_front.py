from career import Career
from pathlib import Path
import tempfile,sys
with tempfile.TemporaryDirectory() as tmp:
    app=Career(Path(sys.argv[1]),Path(tmp))
    for w,h in [(800,600),(1280,800),(1920,1080),(2560,1440),(3440,1440),(3840,2160)]:
        for screen in ['home','difficulty']:
            app.screen=screen
            app.focus=0
            assert app.render(w,h).size==(w,h)
            assert len(app.buttons)==(2 if screen=='home' else 5)
            for x,y,r,b,op in app.buttons:
                assert 0<=x<r<=w and 0<=y<b<=h
                if op[0]=='home':continue
                app.hover((x+r)//2,(y+b)//2)
                assert app.keyboard(40)==op
    app.team=2
    app.start()
    app.action('home',0)
    app.render(1920,1080)
    assert [op[0] for *_,op in app.buttons]==['new','continue','load','quit']
print('Menu e difficoltà OK')
