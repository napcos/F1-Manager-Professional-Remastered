from pathlib import Path
from career import Career
from production import warehouse,stock
import json,sys,tempfile
with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    data=json.loads(a.path.read_text())
    data.update(version='0.3.16',date='1997-01-05',orders=[['1997-01-01',0,3,20000,4]])
    data['manufacturing']['specs']=[[3,38,3,[True,0,1]]]
    a.path.write_text(json.dumps(data))
    a.refresh()
    a.start(0)
    assert a.cash.spent==60000 and stock(a)[0]==1
    assert [u.presente for u in warehouse(a)]==[1,0,0]
    assert warehouse(a)[0].durata==1800000
    for _ in range(2):
        a.store()
        a.refresh()
        a.start(0)
        assert [u.id for u in warehouse(a)]==[1,2,3]
        assert a.cash.spent==60000 and stock(a)[0]==1
    for _ in range(4):a.action('tick',1)
    assert stock(a)[0]==2 and a.cash.spent==60000
    a.action('tick',2)
    a.refresh()
    a.start(0)
    assert stock(a)[0]==3 and a.cash.spent==60000
    assert json.loads(a.path.read_text())['manufacturing']['ids']==[1,2,3]
print('Carriera 0.3.16, ordini parziali, calendario e saldo OK')
