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
    before=a.samples[:]
    click('brakes',65)
    assert a.samples[2:8]==before[2:8] and a.samples[100:106]==before[100:106]
    assert a.samples[8:11]!=before[8:11] and a.cargo['brakes']==dict.fromkeys('012',65)
    click('brakes',47)
    assert a.samples==before
    click('brakes',65)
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

    a.start()
    a.seed=1997
    a.action('tick',0);a.action('tick',0);a.action('room',2);a.action('load_page',0)
    click('depart');click('arrive');click('tactic');click('wait_track')
    click('start_driver',1)
    delay=a.samples[100]
    click('start_driver',0)
    assert a.samples[880:882]==[delay,0] and a.samples[100]==delay
    assert weekend.progress(a)==(delay,[0,1])
    click('next_lap')
    assert weekend.progress(a)[0]==min(a.samples[2]+delay,delay+a.samples[103])
    old=weekend.progress(a)
    click('brakes',27)
    assert weekend.progress(a)==old
    saved=weekend.progress(a)
    a.refresh();a.start(0)
    assert weekend.progress(a)==saved and a.samples[880:882]==[delay,0]
    end=60000+max(weekend.crossings(a,i)[-1] for i in range(2))
    while a.screen=='monitor_gp':click('next_lap')
    w=a.weekends['0']
    assert weekend.elapsed(w,0)==end and w['reports']['0'][0][8:]==[3,3]
    assert 'stagger' not in a.cargo
    for n in (1,2):click('calendar');click('gp_run',n)
    click('calendar');click('tactic');click('start_driver',0)
    click('next_lap');click('start_driver',1)
    assert weekend.progress(a)[1]==[2,0]
    click('recall',1);click('finish_live')
    assert w['runs']==[[12,2]] and weekend.remaining(w)==[0,10]
    assert w['rows'][0][18]>0 and w['rows'][1][18]==0
    print('Partenze sfalsate, passaggi, salvataggio e richiamo in qualifica OK')

    a.start()
    a.seed=1997
    a.action('tick',0);a.action('tick',0);a.action('room',2);a.action('load_page',0)
    click('depart');click('arrive');click('tactic')
    for _ in range(5):click('laps',3)
    click('live')
    other=a.samples[98:196]
    click('next_lap');click('next_lap')
    now=weekend.progress(a)[0]
    click('pit_setup',0)
    assert a.screen=='setup_gp' and a.cargo['parked']==0
    assert a.samples[98:196]==other
    click('adjust',1);click('fuel',1);click('refuel');click('pit_laps',1)
    click('tyres')
    a.render(1280,720)
    assert not any(cmd=='set' and n>=10 for *_,(cmd,n) in a.buttons)
    click('set',1);click('back_tyres')
    a.refresh();a.start(0)
    assert a.screen=='monitor_gp' and a.targets==[0,8]
    assert a.cargo['sets'][0]['plan'][0]==2 and a.setups['0'][0]==35
    click('pit_setup');click('next_lap')
    assert a.screen=='setup_gp' and weekend.progress(a)[1]==[0,4]
    assert weekend.progress(a)[0]>now
    now=weekend.progress(a)[0]
    click('start_driver')
    assert a.samples[98:196]==other and a.samples[880]==now
    assert a.targets==[4,8] and a.tank[0]==4
    a.refresh();a.start(0)
    assert a.samples[98:196]==other
    click('finish_live')
    w=a.weekends['0']
    assert [r[8:] for r in w['reports']['0']]==[[3,0],[4,8]]
    h=w['practice_history']['0']
    assert h[0][1] is None and h[1][0]['before']==h[0][0]['after']
    assert h[1][0]['plan']==[2] and 'pit_runs' not in a.cargo
    for n in (1,2):click('calendar');click('gp_run',n)
    click('calendar');click('tactic');click('live');click('recall',1);click('next_lap')
    click('pit_setup',1);click('pit_laps',1)
    assert weekend.plan(w)==[12,10]
    click('start_driver',1);click('finish_live')
    assert w['runs']==[[0,2],[12,10]] and weekend.remaining(w)==[0,0]
    assert weekend.stage(w)==4
    print('Rientro, cambio treno, assetto, rifornimento e ripartenza OK')

    a.start()
    a.seed=1997
    a.action('tick',0);a.action('tick',0);a.action('room',2);a.action('load_page',0)
    click('depart');click('arrive')
    for step in range(5):
        if step:click('calendar')
        click('gp_run',step)
    click('calendar');click('wall')
    assert a.telemetry[853]==0 and a.telemetry[400]==a.telemetry[410]==1
    initial=a.telemetry[405]
    click('wall_style',1);click('wall_next');click('wall_next')
    assert a.telemetry[853]==2 and 0<a.telemetry[405]<initial
    assert a.telemetry[402]>0 and a.telemetry[403]>0
    snapshot=a.telemetry[:]
    click('wall_style',2)
    a.refresh();a.start(0)
    assert a.screen=='monitor_gp' and a.telemetry[400:]==snapshot[400:]
    assert a.cargo['wall'][-1]==[20,-20] and len(a.weekends['0']['sessions'])==2
    laps=a.tracks[0][0]
    a.cargo['wall'].extend([a.cargo['wall'][-1][:] for _ in range(laps-3)])
    click('wall_next')
    assert a.telemetry[852] and a.telemetry[853]==laps
    finish=a.telemetry[863]
    click('wall_finish')
    assert a.weekends['0']['race_ms']==finish and len(a.weekends['0']['sessions'])==3
    a.refresh();a.start(0)
    assert a.weekends['0']['race_orders'][2]==[20,-20]
    print('Muretto, ordini separati, telemetria, ripresa e arrivo OK')
