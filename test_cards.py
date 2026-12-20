from career import Career
from pathlib import Path
import tempfile,sys
with tempfile.TemporaryDirectory() as tmp:
    v=Career(Path(sys.argv[1]),Path(tmp))
    assert len(v.skin.badges)==19
    v.team=2
    v.start()
    v.action('manage',0)
    for size in [(1280,720),(1920,1080),(2560,1440),(3840,2160)]:
        v.render(*size)
        for op in v.driver_ops:
            l,t,r,b,_=next(row for row in v.buttons if row[-1]==op)
            v.hover((l+r)//2,(t+b)//2)
            assert v.keyboard(40)==op
        v.action(*v.keyboard(43))
        assert v.keyboard(40)==('profile',0)
    v.action('swap',0)
    assert v.pair==[5,4]
    v.render(1280,720)
    v.action('profile',0)
    assert v.index==5
print('Schede piloti OK')
