from career import Career
from pathlib import Path
import tempfile,sys,weekend
with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n)
        a.action(cmd,n)
    a.action('tick',0);a.action('tick',0);a.action('room',2);a.action('load_page',0)
    click('depart');click('arrive')
    import native
    rows=weekend.prepare(a,0)['rows']
    import partenza,sinistri,production
    limits={0:0,6:29880,7:30000,20:299880,21:300000,33:599952,34:600000,
            46:300048,47:300000,60:30120,61:30000,64:7500,65:-1}
    for mix,expected in limits.items():assert native.engine_life(600000,mix)==expected
    from copy import deepcopy
    from unittest.mock import patch
    cargo=deepcopy(a.cargo)
    cargo['mix']={'0':0,'1':34,'2':64}
    with patch.object(a,'cargo',cargo),patch.object(a,'usage',{}),patch.object(a,'wear',{}):
        result=[[r[1],0,2] for r in rows[:2]]
        sinistri.race_end(a,{'rows':rows},result,[0]*941,0,[2,1])
        assert a.wear=={'2/9':0} and 0<a.usage['1/9']<100 and '0/9' not in a.usage
        result[0][2]=0
        sinistri.race_end(a,{'rows':rows},result,[0]*941,0,[0,1])
        assert '0/9' not in a.usage
        result[0][2]=1
        sinistri.race_end(a,{'rows':rows},result,[0]*941,0,[0,1])
        assert a.wear['0/9']==0
    # Lo stato restituito dal cronometro include già i giri completati.
    with patch.object(a,'usage',{'2/9':20}),patch.object(a,'wear',{}):
        trace=[0]*941
        trace[877:880]=[1,73,0]
        sinistri.race_end(a,{'rows':rows},result,trace,0,[2,1])
        assert a.usage['2/9']==27 and a.usage['1/9']==100 and a.wear=={'1/9':0}
    def risk(seed):
        x=(seed^((a.pair[0]+1)*2654435761)^(2*2246822519))&0xffffffff
        return (((x^(x>>16))*3266489917)&0xffffffff)%1000000
    a.seed=next(i for i in range(100000) if risk(i)<10000)
    click('tactic')
    for _ in range(5):click('style',1)
    click('live')
    assert not a.wear
    windows=a.samples[748:880]
    for i in range(0,132,6):
        intervals=windows[i:i+6]
        assert all(x<y for x,y in zip(intervals,intervals[1:])),intervals
    click('finish_live')
    assert a.wear and sinistri.faults(a,0) and not sinistri.faults(a,1)
    print('Incidente',a.wear)
    click('calendar');click('boxes');click('service_gp');click('boxcar',2);click('assign',0)
    assert partenza.seats(a)==[2,1]
    a.refresh();a.start(0)
    assert partenza.seats(a)==[2,1] and sinistri.faults(a,0)
    click('calendar');click('boxes');click('service_gp');click('boxcar',0)
    before=a.cash.balance
    expected=0
    while sinistri.faults(a,0):
        t=sinistri.faults(a,0)[0]
        expected+=sinistri.quote(a,sinistri.key(a,0,t),t)[0]
        click('repair',t)
    assert a.cash.balance==before-expected and a.cargo['wait_ms']>0
    click('assign',0)
    assert partenza.seats(a)==[0,1]
    a.refresh();a.start(0)
    assert not a.wear and a.cash.balance==before-expected
    print('Riparazioni',expected,a.cargo['service_min'],'min')
    a.start()
    a.action('factory',0);click('department',1)
    click('quantity',1);click('quantity',1);click('order');click('order_yes')
    click('office');click('room',2);click('load_page')
    click('advance_load');click('advance_load')
    click('stars',1);click('bulk')
    assert set(a.cargo['parts'])=={1,2}
    click('move',2)

    click('depart');click('arrive');click('boxes');click('service_gp')
    a.action('swap',2)
    assert a.fitted[0][0]==0
    click('swap',1)
    a.wear['1']=46
    a.store()
    a.refresh();a.start(0)
    click('boxes');click('service_gp')
    assert sinistri.faults(a,0)==[2]
    click('repair',2)
    assert not sinistri.faults(a,0)
    print('Matricola, carico e rifiuto del pezzo in sede OK')

    a.start()
    a.action('factory',0);click('department',1)
    click('quantity',1);click('quantity',1);click('order');click('order_yes')
    click('office');click('room',2);click('load_page')
    click('advance_load');click('advance_load')
    click('stars',1);click('bulk')
    click('depart');click('arrive');click('boxes');click('service_gp')
    click('swap',1)
    a.wear['1']=46
    click('swap',2)
    assert a.cargo['parts']==[1] and a.fitted[0][0]==2 and a.wear['1']==46
    a.action('swap',1)
    assert a.fitted[0][0]==2
    click('restore_spare',1);click('swap',1)
    assert not a.wear and a.fitted[0][0]==1
    print('Smontaggio, riparazione e rimontaggio OK')
