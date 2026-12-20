import os,sys,tempfile,json
from pathlib import Path
from notes import Agenda
from window import run
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'note.json'
    v=Agenda(Path(sys.argv[1]),path)
    assert list(map(len,v.pages))==[17,59,5,5]
    for W,H in [(1024,768),(1280,800),(1920,1080),(2560,1440),(3440,1440),(3840,2160)]:
        v.select(0,0)
        v.render(W,H)
        def click(cmd,n):
            l,t,r,b,_=next(i for i in v.buttons if i[-1]==(cmd,n))
            x,y=(l+r)//2,(t+b)//2
            ops=[o for a,c,e,f,o in v.buttons if a<=x<e and c<=y<f]
            assert ops==[(cmd,n)]
            v.action(*ops[0])
        for i,(l,t,r,b,op) in enumerate(v.buttons):
            assert 0<=l<r<=W and 0<=t<b<=H
            for x,y,z,q,o in v.buttons[:i]:
                assert l>=z or x>=r or y>=b or t>=q,(W,H,op,o)
        click('page',12)
        assert v.pages[0][v.index]=='Monza'
        click('tab',1)
        assert v.cat==1
        v.action('step',-1)
        assert v.index==58
        v.render(W,H)
    v.select(0,12)
    v.action('text','Strategia: perché sì')
    v.action('month',1)
    v.action('day',-1)
    v.action('date',0)
    assert json.loads(path.read_text())['0/12']['date']==[2,28]
    v.action('clear',0)
    v.action('undo',0)
    assert v.body=='Strategia: perché sì'
    os.environ.update(SDL_VIDEODRIVER='dummy',SDL_VIDEO_DRIVER='dummy',F1MAN_RENDERER='software')
    run(v,1280,800,once=True)
    print('Agenda OK')
