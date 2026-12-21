import sys,tempfile,json
from pathlib import Path
from career import Career
with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    first=a.path
    legacy=json.loads(first.read_text())
    legacy.pop('forecast')
    legacy['version']='0.2.4'
    legacy['production'][3]=7
    first.write_text(json.dumps(legacy))
    def resume():
        a.refresh()
        a.start(next(i for i,s in enumerate(a.saves) if s[1]==first))
    resume()
    f=a.finance
    assert a.production[3]==7 and not f.principal
    def click(cmd,n=0):
        a.render(1280,720)
        l,t,r,b,_=next(row for row in a.buttons if row[-1]==(cmd,n))
        assert [op for x,y,z,q,op in a.buttons if x<=(l+r)/2<z and y<=(t+b)/2<q]==[(cmd,n)]
        a.action(cmd,n)
    click('phone')
    click('bank')
    assert a.screen=='bank' and not a.desk.dialog
    click("bank_sim")
    click('principal',1)
    click('duration',1)
    click('rate',1)
    assert (f.principal,f.duration,f.rate)==(250000,18,7)
    for duration in range(6,61,6):
        f.duration=duration
        for rate in (0,6,30):
            f.rate=rate
            rows=f.schedule()
            assert len(rows)==duration and rows[-1][-1]==0
            assert sum(r[0] for r in rows)==250000
            assert all(i==0 for c,i,b in rows) == (rate==0)
    click('clear_loan')
    assert sum(sum(row) for row in f.schedule())==0
    a.action('principal',8)
    a.action('duration',2)
    a.action('months',5)
    a.action('sort_by',1)
    a.action('plan',0)
    a.action('days',10)
    rows=f.schedule()
    assert rows[5][2]==1499996 and sum(i for c,i,b in rows)==125000
    assert sum(c+i for c,i,b in rows[:6])==553754
    assert json.loads(first.read_text())==legacy
    click('save_forecast')
    expected=f.snapshot(a)
    a.start()
    assert f.planned is None and f.principal==0
    resume()
    assert f.snapshot(a)==expected and a.production[3]==7
    click('ledger')
    a.render(3840,2160)
    print('Banca, preventivo, importazione 0.2.4 e separazione carriere OK')
