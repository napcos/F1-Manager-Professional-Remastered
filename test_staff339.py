from datetime import date
from pathlib import Path
import tempfile,sys,native
from career import Career
with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    a.seed=1997
    a.retiring={a.pair[1]}
    a.mail.update_contracts(a)
    assert not any(e.key.startswith(f"renew-{a.pair[1]}-") for e in a.mail.items)
    a.retiring.clear()
    e=a.engineers
    assert len(a.finance.mechanic_rates)==95 and not any(a.finance.mechanic_rates)
    assert e.bonuses(a,0,False)==[0,0,0]
    a.finance.mechanic_rates[10:15]=[0,100,200,300,400]
    assert e.bonuses(a,16,False)[1:]==[16000,0]
    assert native.pit_delay(5,16)==0 and native.pit_delay(4,15)==200
    assert native.engineer_level(0,1,1,4)==5 and native.engineer_level(0,0,1,4)==4
    a.season.today=date(1997,12,31)
    a.cash.settle(a)
    e.update(a)
    for i,p in enumerate(e.people):
        orig=e.original[i]
        n=int(a.finance.engineer_terms[i][2]!=1)
        assert p.age==orig.age+n
        assert p.experience==orig.experience+n*bool(orig.team)
        assert p.f1==orig.f1+n*bool(orig.team)
        assert orig.rating<=p.rating<=5
    current=e.people.copy()
    a.store()
    a.refresh()
    a.start(0)
    assert e.people==current
    print('Compleanni, contratti, premi meccanici e ritardo box OK')
