from datetime import date
from pathlib import Path
import tempfile,sys,json
import native,tecnica,weekend
from career import Career

with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    tecnica.restore(a,{'seed':183})
    initial=a.rivals
    proposal=a.proposal
    a.season.today=date(1997,1,31)
    a.cash.settle(a)
    tecnica.update(a)
    jan=a.rivals
    levels=a.finance.levels.copy()
    a.finance.levels=[1]*19
    tecnica.update(a)
    assert a.rivals==jan and a.tech_months==[levels[:12]]
    a.finance.levels=levels
    a.season.today=a.season.end
    a.cash.settle(a)
    tecnica.update(a)
    dec=a.rivals
    assert len(a.tech_months)==12
    a.screen='calendar'
    a.action('new_year',1997)
    assert a.rules==proposal and a.season.today==date(1998,1,1)
    assert len(a.tech_history)==1 and not a.tech_months
    assert a.rivals[2]==initial[2] and not a.tech_impact[2]
    assert min(a.tech_impact)<0<max(a.tech_impact)
    for i,(mass,down,drag,cycles) in enumerate(a.rivals[:12]):
        assert cycles==0 and abs(mass-max(dec[i][0],proposal[0]))<0.001
        if not a.tech_impact[i]:assert [down,drag]==dec[i][1:3]
        else:assert down<dec[i][1] and drag>dec[i][2]
    assert a.rivals[0][:3]!=initial[0][:3]
    saved=a.rivals,a.tech_impact,a.proposal
    a.refresh()
    a.start(0)
    assert (a.rivals,a.tech_impact,a.proposal)==saved
    w=weekend.prepare(a,0)
    for r in w['rows']:assert r[19:]==native.profile(a.rivals[r[0]])
    a.action('factory',0)
    a.action('department',5)
    a.render(1280,720)
    a.season.today=date(1998,1,31)
    a.cash.settle(a)
    tecnica.update(a)
    assert a.rivals!=saved[0] and a.tech_impact==saved[1]
    a.store()
    updated=a.rivals
    a.refresh()
    a.start(0)
    assert updated==a.rivals
    old=json.loads(a.path.read_text())
    old['history'][0].pop('tech_months')
    old['manufacturing'].pop('tech_months')
    old['version']='0.3.51'
    a.path.write_text(json.dumps(old))
    a.refresh()
    a.start(0)
    assert not a.tech_history and not any(a.tech_impact)
    assert a.rivals==native.technical(a.tables,183,1,2,a.finance.levels,1)[2]
    history=[[levels[:12]]*12]*50
    for years in (5,10,20,50):
        rules,_,teams=native.technical(a.tables,183,0,2,levels,years,history[:years])
        assert all(m>=rules[0] and 1<=d<=100 and 1<=r<=100 for m,d,r,_ in teams)
    try:native.technical(a.tables,183,0,2,levels,1,[[[0]*12]*12])
    except ValueError:pass
    else:raise AssertionError('Livelli non validi')
    print('Chiusura mensile, norme, continuità IA, salvataggi e 50 stagioni OK')
