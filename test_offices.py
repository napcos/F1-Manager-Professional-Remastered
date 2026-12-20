from offices import Offices
from pathlib import Path
import tempfile,sys,os,json
from window import run
with tempfile.TemporaryDirectory() as temp:
    file=Path(temp)/'note.json'
    app=Offices(Path(sys.argv[1]),file)
    assert len(app.tracks)==17 and app.tracks[0]==(58,5268,305602)
    def hit(op):
        l,t,r,b,_=next(item for item in app.buttons if item[-1]==op)
        x,y=(l+r)/2,(t+b)/2
        assert [c for a,b,w,h,c in app.buttons if a<=x<w and b<=y<h]==[op]
        app.action(*op)
    for W,H in [(1280,720),(1280,800),(1920,1080),(3440,1440),(3840,2160)]:
        def draw():
            app.render(W,H)
            for x,y,r,b,op in app.buttons:assert 0<=x<r<=W and 0<=y<b<=H,op
        app.room=0
        draw();hit(('help',0))
        draw();hit(('open',3))
        assert app.editing and app.cat==3
        draw();hit(('return',0))
        draw();hit(('room',1))
        draw();hit(('open',4))
        assert app.cat==2 and app.index==2
        app.back()
        draw();hit(('room',2))
        draw();hit(('track',12))
        draw();hit(('open',0))
        assert app.pages[app.cat][app.index]=='Monza'
        app.action('text','Gomme da asciutto')
        app.action('save',0)
        assert json.loads(file.read_text())['0/12']['text']=='Gomme da asciutto'
        app.action('clear',0)
        app.action('save',0)
        app.back()
        assert app.room==2
    app.room=0
    app.action('open',3)
    app.action('text','Prova')
    assert app.back() and not app.editing
    assert not app.can_exit() and app.editing
    app.action('undo',0)
    app.back()
    os.environ.update(SDL_VIDEODRIVER='dummy',SDL_VIDEO_DRIVER='dummy',F1MAN_RENDERER='software')
    run(app,1280,720,once=True)
    print('Navigazione e note OK')
