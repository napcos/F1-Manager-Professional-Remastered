from career import Career
from pathlib import Path
from datetime import date
import tempfile,sys
import mercato_tecnici as mt

with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    a.seed=1997
    e=a.engineers
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n,e.selected,e.offer)
        a.action(cmd,n)
    def reload():
        a.refresh()
        a.start(0)
    def january(y):
        a.season.today=a.season.end
        a.screen='calendar'
        a.action('new_year',y)
        assert a.season.today.year==y+1
    e.open(a,4)
    old=e.selected
    cost=e.people[old].annual//26*24//1000*1000 or 150000
    click('tech_fire')
    click('tech_cancel')
    assert not a.cash.dismissals
    click('tech_fire')
    click('tech_confirm_fire')
    reload()
    assert a.cash.dismissals[-1][1]==cost and e.heads[4] is None
    i=next(i for i,p in enumerate(e.people) if not p.team and p.role==5 and i!=old)
    e.open(a)
    a.action('eng_filter',1)
    a.action('eng_pick',i)
    click('tech_open')
    before=e.offer.copy()
    click('tech_info')
    click('tech_info')
    assert e.offer==before
    for _ in range(20):a.action('tech_adjust',-2)
    click('tech_bid')
    assert e.offer[10] in (2,3,4)
    click('tech_adjust',5)
    click('tech_bid')
    click('tech_sign')
    reload()
    assert e.heads[4]==i and e.people[i].months==12
    assert e.book[i][6]==1
    a.action('staff',0)
    click('crew_morale')
    click('engineers',4)
    assert e.selected==i and isinstance(e.offer,list)
    click('tech_adjust',4)
    click('tech_adjust',5)
    click('tech_bid')
    click('tech_sign')
    reload()
    assert e.future[i][2]==1999
    january(1997)
    assert e.heads[4]==i and e.people[i].months==24
    j=next(j for j,p in enumerate(e.people) if p.team and p.team!=e.team and mt.terms(e,a,j)[1])
    role=e.people[j].role
    e.open(a)
    a.action('eng_filter',2)
    a.action('eng_pick',j)
    click('tech_open')
    click('tech_adjust',5)
    click('tech_bid')
    click('tech_sign')
    assert e.people[j].team!=e.team and not e.valid(i,role-1)
    a.season.today=date(1998,9,1)
    a.cash.settle(a)
    mt.update(e,a)
    from dataclasses import replace
    veteran=next(k for k,p in enumerate(e.people) if k not in e.future and p.team and p.months<=12)
    e.people[veteran]=replace(e.people[veteran],age=61)
    mt.events(e,a)
    retired=e.retired.copy()
    assert veteran in retired and mt.terms(e,a,veteran)[1] is None
    a.store()
    reload()
    assert e.retired==retired and e.stage==9
    january(1998)
    reload()
    assert e.heads[role-1]==j and e.people[j].team==e.team and e.heads[4]==i
    assert veteran in e.retired and not e.people[veteran].team
    print('Licenziamento, assunzione, rinnovo, trasferimento e salvataggi OK')
    # Una trattativa interrotta a dicembre resta sospesa a gennaio.
    a.season.today=a.season.end
    a.cash.settle(a)
    mt.update(e,a)
    mt.events(e,a)
    k=next(k for k in e.heads if k is not None and mt.terms(e,a,k)[1])
    e.open(a,e.heads.index(k))
    click('tech_open')
    for _ in range(500):
        if not e.offer[0]:break
        a.action('tech_adjust',-1)
    click('tech_bid')
    assert e.offer[10]==5
    reload()
    assert mt.terms(e,a,k)[1] is None
    january(1999)
    assert 'un mese' in mt.terms(e,a,k)[0]
    a.season.today=date(2000,2,1)
    mt.update(e,a)
    assert 'sospesa' not in mt.terms(e,a,k)[0]
    print('Blocco dopo il rifiuto e riapertura a febbraio OK')
