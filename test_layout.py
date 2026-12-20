from pathlib import Path
from itertools import combinations
from career import Career
from effects import focus
import tempfile,sys

def separate(items):
    for (x,y,r,b),(l,t,z,q) in combinations(items,2):
        assert r<=l or x>=z or b<=t or y>=q, ((x,y,r,b),(l,t,z,q))

with tempfile.TemporaryDirectory() as tmp:
    app=Career(Path(sys.argv[1]),Path(tmp))
    app.team=2
    app.start()
    app.hints=app.desk.shortcuts=True
    for w,h in [(1920,1080),(2560,1440),(3840,2160)]:
        nav=None
        for room in range(3):
            app.room=room
            im=app.render(w,h)
            if len(sys.argv)>2 and w==1920:
                im.save(str(Path(sys.argv[2])/(['Organizzazione','Sviluppo','Circuiti'][room]+'-0.2.9.png')))
            assert im.size==(w,h)
            row=[p[:4] for p in app.buttons if p[-1][0]=='room' and p[1]>h*.9]
            assert len(row)==3 and (nav is None or nav==row)
            nav=row
            separate([p[:4] for p in app.buttons])
            if room==2:continue
            separate(app.desk.labels)
            assert len(app.desk.labels)==8+room
            src=app.rooms[room]
            _,_,x,y,(sw,sh)=app.cache
            assert x==y==0 and sw==w and abs(sh-w*src.height/src.width)<=.5
            for l,t,r,b,label,op in app.desk.spots:
                for point in [(l,t),(r-1,b-1),((l+r)//2,(t+b)//2)]:
                    assert focus(app,point)[0]=='help'
                    assert app.desk.hit(*point)[4]==label
            for l,t,r,b,op in app.buttons[-6:]:
                assert focus(app,((l+r)//2,(t+b)//2))[1]==(l,t,r,b)
        print(w,h,'OK')
