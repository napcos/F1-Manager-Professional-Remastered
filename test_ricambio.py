from career import Career
from datetime import date
from pathlib import Path
import tempfile,sys,struct,ricambio,native
with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    a.seed=1997
    assert len(a.finance.names)==130
    before=a.drivers.copy()
    initial=a.ages.copy()
    a.season.today=date(1997,8,31)
    a.action('tick',1)
    assert a.retiring and a.debuts
    retired=set(a.debuts)
    archived=a.drivers.copy()
    assert all(a.ages[i]==v+int(1<a.birth[i][2]<=9) for i,v in enumerate(initial) if i not in retired)
    a.refresh()
    a.start(0)
    assert set(a.debuts)==retired
    starting={}
    for i in retired:
        p=a.eco.drivers[i]
        starting[i]=native.generated_salary(p.talent,p.experience,p.form,p.focus)
        assert p.annual==starting[i]
    a.season.today=date(1997,12,31)
    a.screen='calendar'
    a.action('new_year',1997)
    assert a.history[-1]['names']==archived
    for i in retired:
        assert a.drivers[i]!=before[i]
        p=a.eco.drivers[i]
        assert 18<=a.ages[i]<=25 and 70<=p.talent<=100
        if i in a.free:
            assert p.annual==starting[i]
        else:
            assert p.annual==a.pay[str(i)][0]
            assert p.annual in [starting[i]//100*rate for rate in range(80,121)]
        assert struct.unpack_from('<I',a.lap_data,38404+i*568+168)[0]==p.talent
    names=a.drivers.copy()
    a.refresh()
    a.start(0)
    assert a.drivers==names
    print(len(retired),'esordienti, stipendi, compleanni, pista e archivio OK')
