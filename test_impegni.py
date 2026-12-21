from pathlib import Path
from datetime import date
import tempfile,sys,json
from career import Career
from market import Market

with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    a.action('tick',2)
    a.cash.sign(a,56)
    assert a.cash.sponsor is None  # Un fornitore non paga rate commerciali.
    i=max((j for j in range(85) if j not in a.finance.partners),key=lambda j:a.finance.quote(a.team,j))
    a.cash.sign(a,i)
    annual=a.finance.quote(a.team,i)
    before=a.cash.balance
    first,second=a.pair
    new=next(iter(a.candidates()))
    a.contracts.signed[first]=[2,115,100,100]
    a.market=Market(a,[[second,new,130,'1997-01-02','won']])
    wages,slots,vals=a.cash.commitments(a)
    s=a.eco.drivers[first].annual*115//100
    n=a.eco.drivers[new].annual*130//100
    assert vals[3:]==(s,s*2,s,0)
    a.market.live[second][4]='signed'
    a.store()
    a.refresh()
    a.start(0)
    wages,slots,vals=a.cash.commitments(a)
    assert slots==[(first,2),(new,1)] and vals[3:]==(s+n,s*2+n,s,n)
    assert vals[0]==annual-annual//12 and vals[1]==11*sum(wages)
    assert before==a.cash.balance and vals[2]==before+vals[0]-vals[1]-11*97083
    a.action('ledger',0)
    a.action('monthly',0)
    a.render(1280,720)
    assert any(op==('commitments',0) for *_,op in a.buttons)
    a.action('commitments',0)
    assert a.screen=='commitments'
    for w,h in [(1280,720),(1920,1080),(3840,2160),(1920,800)]:
        frame=a.render(w,h)
        if w==1280:frame.resize((640,360)).save(Path(tmp)/'test.png' if len(sys.argv)<3 else sys.argv[2])
    a.back()
    assert a.screen=='monthly'
    a.season.reset('1997-12-31')
    a.cash.settle(a)
    a.cash.settle(a)
    assert a.cash.balance==vals[2] and len(a.cash.rows)==12
    assert a.cash.commitments(a)[2][:3]==(0,0,vals[2])
    a.store()
    data=json.loads(a.path.read_text())
    assert data['cash'].pop('agreed')==annual
    data['version']='0.3.17'
    a.path.write_text(json.dumps(data))
    a.refresh()
    a.start(0)
    assert a.cash.agreed==annual and a.cash.balance==vals[2]
print('Firma a febbraio, rinnovo, nuovo pilota, 12 chiusure e migrazione OK')
