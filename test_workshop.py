from career import Career
from pathlib import Path
import tempfile,sys,json
with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    first=a.path
    first.write_text(json.dumps(dict(version='0.2.3',team=2,pair=a.pair)))
    def resume():
        a.refresh()
        a.start(next(i for i,row in enumerate(a.saves) if row[1]==first))
    resume()
    assert a.production==[0]*9
    a.action('factory',0)
    def hit(op):
        a.render(1280,720)
        l,t,r,b,_=next(row for row in a.buttons if row[-1]==op)
        assert [o for x,y,z,q,o in a.buttons if x<=(l+r)/2<z and y<=(t+b)/2<q]==[op]
        a.action(*op)
    hit(('department',2))
    hit(('part',6))
    hit(('department',1))
    hit(('quantity',-1))
    assert a.production[6]==0
    hit(('quantity',1))
    hit(('quantity',1))
    hit(('department',4))
    hit(('vehicle',2))
    assert a.vehicle==2
    a.start()
    assert sum(a.production)==0
    resume()
    assert a.production==[0]*6+[2,0,0]
    print('Piani, salvataggi 0.2.3 e separazione carriere OK')
