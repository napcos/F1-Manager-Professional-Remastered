import os,sys
from hd import View,prepare,Path,scale2x,np
from window import run
v=View(prepare(Path(sys.argv[1])))
assert [len(g) for g in v.groups]==[107,12278,94,799,799]
assert len(v.pals)==71
assert scale2x(np.array([[4]],np.uint8)).tolist()==[[4,4],[4,4]]
for s in range(5):
    v.action('section',s)
    for m in range(4):
        v.mode=m
        im=v.render(1280,800)
        assert im.size==(1280,800)
    v.step(-1)
    v.render(960,540)
    v.step(1)
v.section=0
v.clean=True
for W,H in [(1920,1080),(2560,1440),(3440,1440),(3840,2160),(1280,800)]:
    v.mode=1
    a=v.render(W,H)
    v.mode=2
    b=v.render(W,H)
    margin=(W-round(H*4/3))//2
    box=margin,0,margin+round(H*4/3),H
    assert a.crop(box).tobytes()==b.crop(box).tobytes()
    assert a.getpixel((0,0))==(16,23,31)
v.clean=False
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_VIDEO_DRIVER']='dummy'
os.environ['F1MAN_RENDERER']='software'
run(v,1280,800,once=True)
print('Test HD e rendering SDL fuori schermo OK')
