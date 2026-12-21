from pathlib import Path
import tempfile,sys
from career import Career
import native
with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    a.seed=1997
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n,a.market.proposal)
        a.action(cmd,n)
    def reload():
        a.refresh()
        a.start(0)
    def january(year):
        a.season.today=a.season.end
        a.screen='calendar'
        a.action('new_year',year)
        assert a.season.today.year==year+1
    before=a.cash.payments(a)
    a.action('market',0)
    click('talk_open')
    ids=a.market.pool(a)[:7]
    click('talk_pick',ids[5])
    click('talk_role',3)
    for _ in range(1000):
        if not a.market.proposal[0]:break
        a.action('talk_edit',-1)
    click('talk_send')
    assert a.market.proposal[10]==5
    reload()
    a.action('market',0)
    click('talk_open')
    click('talk_pick',ids[5])
    click('talk_role',3)
    assert a.market.proposal is None
    for k in (3,4,5,1,2):
        click('talk_pick',ids[k-1])
        click('talk_role',k)
        if k!=5:click('talk_edit',4)
        for _ in range(990):
            v=a.market.proposal
            if v[11]>=v[5] and v[11]>v[9]:break
            a.action('talk_edit',1)
        click('talk_send')
        click('talk_sign')
        assert len(a.driver_deals)==len(set(r[1] for r in a.driver_deals))
    assert a.cash.payments(a)==before
    assert a.driver_totals[3]==31
    click('talk_pick',ids[6])
    for role in range(1,6):
        click('talk_role',role)
        assert a.market.proposal is None
    deals=a.driver_deals.copy()
    reload()
    assert a.driver_deals==deals and len(a.market.live)==2
    assert a.cash.commitments(a)[2][3]==sum(r[4] for r in deals)
    january(1997)
    reload()
    assert a.pair==ids[:2]
    assert len(a.driver_deals)==3
    assert a.cash.payments(a)[0]==sum(r[4]//12 for r in deals)
    assert not set(ids[:5]).intersection(i for j,p in enumerate(a.pairs) if j!=a.team for i in p)
    assert a.cash.commitments(a)[2][3]==sum(r[4] for r in deals if r[0]!=5)
    january(1998)
    reload()
    assert len(a.driver_deals)==2 and a.pair==ids[:2]
    january(1999)
    assert not a.driver_deals
    print('Due titolari, tre collaudatori, scadenze, griglia e stipendi OK')
