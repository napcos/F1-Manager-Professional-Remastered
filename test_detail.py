from career import Career
from detail import render
from pathlib import Path
import tempfile,sys
with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    original=a.path.read_bytes()
    for kind,items in [('portrait',a.skin.faces),('sponsor',[v[2] for v in a.finance.sponsors]),('sprite',a.skin.badge_sources+[a.skin.car_source,a.skin.art['928/0'],a.skin.art['931/0']])]:
        for im in items:
            before=im.tobytes()
            size=(3*im.width,3*im.height)
            out=render(im,size,kind)
            assert out.size==size and im.tobytes()==before
            if im.mode=='RGBA':assert out.getchannel('A').getextrema()==(0,255)
    for screen in ['home','teams','drivers','sponsors']:
        a.screen=screen
        enhanced=a.render(1280,720)
        buttons=list(a.buttons)
        a.action(*a.keyboard(65))
        assert not a.skin.detail
        standard=a.render(1280,720)
        assert a.buttons==buttons and enhanced.tobytes()!=standard.tobytes()
        a.action(*a.keyboard(65))
        assert a.render(1280,720).tobytes()==enhanced.tobytes()
    assert a.path.read_bytes()==original
    print('Risorse, trasparenze e confronto F8 OK')
