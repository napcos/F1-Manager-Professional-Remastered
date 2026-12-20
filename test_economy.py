from career import Career
from economy import generated_salary
from pathlib import Path
import tempfile,sys,json
iso=Path(sys.argv[1])
with tempfile.TemporaryDirectory() as t:
    root=Path(t)
    old=root/'carriere'/'precedente'/'carriera.json'
    old.parent.mkdir(parents=True)
    old.write_text('{"version":"0.6.1","team":2,"pair":[4,5]}')
    v=Career(iso,root)
    v.action('continue',0)
    eco=v.eco
    assert eco.initial==15000000 and eco.points==[10,6,4,3,2,1]
    assert len(eco.drivers)==59
    for i,p in enumerate(eco.drivers):
        assert min(p.annual,p.point,p.world)>=0
        assert all(0<=a<=100 for a in list(vars(p).values())[3:])
        for pos,score in enumerate([0,10,6,4,3,2,1]):
            costs=eco.project([i,(i+1)%59],12,[pos,0],0)
            assert costs[0]==(p.annual-p.annual%12,p.point*score,p.world)
    assert eco.project(v.pair,1,[1,3],-1)==[(1583333,250000,0),(541666,54000,0)]
    assert sum(map(sum,eco.project(v.pair,1,[1,3],-1)))==2428999
    for talent,expected in [(80,128000),(81,628000),(95,652000),(96,2652000),(100,4660000)]:
        assert generated_salary(talent,0,0,0)==expected
    for op,n in [('manage',0),('details',0),('budget',0),('place_gp',1),('place_gp',8),
                 ('title_gp',0),('title_gp',1),('months',30)]:
        v.action(op,n)
    assert v.places==[0,1] and v.champion==1 and v.months==12
    assert json.loads(old.read_text())['version']=='0.6.1'
    for w,h in [(1280,720),(1280,800),(1920,1080),(3440,1440),(3840,2160)]:
        for page in ['budget','details','offer']:
            v.proposed=26
            v.screen=page
            v.render(w,h)
            for x,y,r,b,op in v.buttons:
                assert 0<=x<r<=w and 0<=y<b<=h
                assert [c for l,t,z,q,c in v.buttons if l<=(x+r)/2<z and t<=(y+b)/2<q]==[op]
    print('Economia OK')
from economy import DosRandom,rival_salary
r=DosRandom(1)
assert [r.draw(0,32766) for _ in range(3)]==[16838,5758,10113]
r=DosRandom(1)
assert rival_salary(100099,r)==101000
assert rival_salary(100099,r)==87000
assert all(80000<=rival_salary(100000,r)<=120000 for _ in range(5000))
print('Sequenza e variazione stipendi OK')
