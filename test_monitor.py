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
    click('tactic')
    for _ in range(3):click('laps',1)
    click('style',1);click('style',2)
    click('live');click('next_lap')
    assert a.screen=='monitor_gp'
    a.render(1280,720)
    assert not any(l<713 and r>567 and t<555 and b>531 for l,t,r,b,_ in a.buttons)
    snapshot=a.samples[:]
    click('recall',0)
    a.refresh();a.start(0)
    assert a.screen=='monitor_gp' and a.cargo['live']==[2,3,0]
    assert snapshot[2:8]==a.samples[2:8]
    click('next_lap')
    w=a.weekends['0']
    assert w['reports']['0'][0][8:]==[3,3]
    best={r[0]:r[1] for r in w['sessions'][0]}
    click('repeat');click('live');click('finish_live')
    assert len(w['sessions'])==1 and len(w['reports']['0'])==2
    assert all(not best[r[0]] or 0<r[1]<=best[r[0]] for r in w['sessions'][0])
    for n in (1,2):click('calendar');click('gp_run',n)
    click('calendar');click('tactic');click('live');click('recall',0);click('finish_live')
    assert w['runs'][0]==[2,12] and w['rows'][0][18]==0
    print('Monitor, richiamo, ripresa e uscite multiple OK')

    a.start()
    a.action('tick',0);a.action('tick',0);a.action('room',2);a.action('load_page',0)
    click('depart');click('arrive');click('tactic')
    click('setup',1);click('return')
    assert a.screen=='tattica_gp'
    click('laps',3);click('fuel',3);click('refuel',1)
    click('start_driver',0)
    assert a.targets==[3,0]
    a.refresh();a.start(0)
    assert a.targets==[3,0] and a.cargo['solo']==0
    click('finish_live')
    w=a.weekends['0']
    assert w['reports']['0'][0][8:]==[3,0]
    assert w['practice_history']['0'][0][1] is None
    elapsed=weekend.elapsed(w,0)
    click('repeat')
    assert a.cargo['practice']==[3,4] and a.cargo['loaded'][1]==5
    click('start_driver',1);click('finish_live')
    assert w['reports']['0'][1][8:]==[0,4] and weekend.elapsed(w,0)>elapsed
    for n in (1,2):click('calendar');click('gp_run',n)
    click('calendar');click('tactic');click('laps',2)
    click('start_driver',0);click('finish_live')
    assert weekend.plan(w)==[0,11] and w['runs']==[[12,0]]
    first=w['rows'][0][18]
    click('calendar');click('tactic')
    click('start_driver',1);click('finish_live')
    assert w['runs']==[[12,0],[0,11]] and w['rows'][0][18]==first>0 and w['rows'][1][18]>0
    assert weekend.stage(w)==4 and 'solo' not in a.cargo
    print('Uscite individuali, assetto, pneumatici, cronometro e tempi di qualifica OK')
