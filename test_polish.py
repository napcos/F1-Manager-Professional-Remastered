from pathlib import Path
from career import Career
from effects import focus
import tempfile,sys

with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    for team in range(8):
        a.team=team
        a.start()
    assert len(a.skin.maps)==len(a.tracks)==17
    assert len(set(m.tobytes() for m in a.skin.maps))==17
    def select(cmd,n):
        l,t,r,b,op=next(row for row in a.buttons if row[-1]==(cmd,n))
        assert focus(a,((l+r)//2,(t+b)//2))[1]==(l,t,r,b)
        a.action(*op)
    for i in range(17):
        a.action('calendar',0)
        a.action('view_track',i)
        a.action('track',i)
        a.render(1280,720)
        select('open',0)
        assert a.editing and a.cat==0 and a.index==i
        a.action('return',0)
    for w,h in [(1920,1080),(2560,1440),(3840,2160)]:
        a.action('home',0)
        a.action('load',0)
        a.render(w,h)
        select('page_saves',1)
        a.render(w,h)
        _,path,team,pair=a.saves[7]
        select('continue',7)
        assert a.screen=='office' and (a.path,a.team,a.pair)==(path,team,pair)
        print(w,h,'OK')
