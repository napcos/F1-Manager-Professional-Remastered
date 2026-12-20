from production import snapshot as a_snapshot
from pathlib import Path
import tempfile,sys,json,shutil
import native
from career import Career,VERSION
with tempfile.TemporaryDirectory() as t:
    base=Path(t)
    if len(sys.argv)>2:
        shutil.copytree(sys.argv[2],base,dirs_exist_ok=True)
    else:
        folder=base/'carriere'/'1997-test'
        folder.mkdir(parents=True)
        data=dict(version='0.3.8',team=2,pair=[4,5],production=[0,0,0,9,0,0,0,0],
                  staff_changes=[],market=[],date='1997-01-01',read_mail=[],
                  forecast=[-1,0,1250000,12,6,6,0,0,-1,4,5],renewals={'4':[2,115,100,100]})
        (folder/'carriera.json').write_text(json.dumps(data))
        (folder/'note.json').write_text(json.dumps({'0:0':{'text':'Città di Monza 🏁','date':[9,3]}}))
    a=Career(Path(sys.argv[1]),base)
    a.start(0)
    original=json.loads(a.path.read_text())
    assert original['version']=='0.3.8'
    assert a.contracts.signed[4]==[2,115,100,100] and a.production[3]==9
    assert a.finance.principal==1250000 and a.months==6
    a.store()
    a.persist()
    assert json.loads(a.path.read_text())==dict(original,production=original["production"]+[0],manufacturing=a_snapshot(a),version=VERSION,cash={'first':1,'rows':[],'sponsor':None})
    a.refresh()
    a.start(0)
    assert a.data['0:0']['text']=='Città di Monza 🏁'
    valid=a.path.read_bytes()
    for bad in ([4,4],[4,59],None,[False,1]):
        try:native.save(a.path,dict(original,pair=bad))
        except OSError:pass
        else:raise AssertionError(bad)
        assert a.path.read_bytes()==valid
    f=base/'carriere'/'broken'/'carriera.json'
    f.parent.mkdir()
    f.write_bytes(valid+b'garbage')
    a.refresh()
    assert len(a.saves)==1
    assert native.balance((500,1000,200,300,10),[(100,15,0)],15000,100)==(115,1625,13975)
print('Migrazione 0.3.8, note UTF-8, protezione del salvataggio e bilancio OK')
