from career import Career
from pathlib import Path
import tempfile,sys,native,production,json
with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    a.action('factory',0)
    a.action('department',1)
    a.action('part',7)
    a.action('material',5)
    for position,cost in [(2,83000),(73,367000),(74,371000),(75,375000)]:
        a.action('set_resources',position)
        assert production.quote(a)[0]==cost
    for i in range(9):
        a.action('part',i)
        prev=(0,0,0)
        for x in range(76):
            a.resources=x
            now=production.quote(a)
            assert all(p<=n for p,n in zip(prev,now))
            prev=now
            a.material=1
            base=production.quote(a)
            assert base[0]*5==now[0] and base[1]==now[1] and base[2]<=now[2]
            for level in range(2,5):
                a.material=level
                price,days,grade=production.quote(a)
                assert price==level*base[0] and days==base[1] and base[2]<=grade<=now[2]
            a.material=5
    a.action('part',7)
    a.action('set_resources',74)
    a.action('quantity',1)
    a.action('order',0)
    a.action('order_yes',0)
    a.action('material',1)
    a.action('set_resources',0)
    assert a.orders[0][3:]==[371000,8] and a.specs[0][:2]==[5,74]
    a.action('office',0)
    a.action('tick',2)
    a.action('factory',0)
    a.action('department',2)
    a.action('revision',0)
    assert a.designs[7][:2]==[True,1] and a.specs[0][3][:2]==[True,0]
    a.refresh()
    a.start(0)
    assert a.designs[7][:2]==[True,1] and a.specs[0][:2]==[5,74]
    old=json.loads(a.path.read_text())
    old.pop('manufacturing')
    old['cash'].pop('supplies')  # La 0.3.15 non registrava acquisti di materiali.
    old['production']=old['production'][:8]
    old['version']='0.3.15'
    a.path.write_text(json.dumps(old))
    a.refresh()
    a.start(0)
    assert a.specs==[None] and a.orders[0][3:]==[371000,8] and len(a.production)==9
print('9 componenti, 76 posizioni, materiali, provenienza e migrazione OK')
