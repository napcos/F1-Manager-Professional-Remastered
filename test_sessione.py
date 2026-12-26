from career import Career
from pathlib import Path
import tempfile,sys,weekend
with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    # Fissa anche lo sviluppo dei rivali prima di cercare il giro nel traffico.
    a.seed=1997
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n)
        a.action(cmd,n)
    a.action('tick',0);a.action('tick',0);a.action('room',2);a.action('load_page',0)
    click('depart');click('arrive')
    import native
    rows=weekend.prepare(a,0)['rows']
    # Seme della serie climatica di Melbourne con pioggia dal secondo campione.
    series=native.climate(a.climate,0,2172)
    weather=(series,0)
    assert weekend.reading(weather,259459)[0]!=3 and weekend.reading(weather,259460)[0]==3
    clear=(series[:5]*112,0)
    def practice(climate,gears=None,mix=None,fuel=None,brakes=None):
        trace=[0]*308
        trace[197]=3600000
        trace[198:220]=[500000]*22
        trace[198]=1000
        trace[199]=300000
        native.weekend(a.lap_data,0,0,42,rows,stint=[6,0],monitor=trace,weather=climate,gears=gears,mix=mix,fuel=fuel,brakes=brakes)
        return trace
    wet=practice(weather)
    dry=practice(clear)
    assert practice(clear,brakes=[47,94])==dry
    for conditions in (clear,weather):
        assert practice(conditions,brakes=[27,47])[11]>practice(conditions,brakes=[65,47])[11]
    default=[15,28,40,52,60]
    short=[5,8,11,14,16]
    assert practice(clear,[default,short])==dry
    assert practice(clear,[short,default])[2:8]!=dry[2:8]
    lean,rich=[6,0],[6,0]
    slow=practice(clear,mix=[10,30],fuel=lean)
    fast=practice(clear,mix=[50,30],fuel=rich)
    assert slow[2:8]!=fast[2:8] and lean[2]<rich[2],(lean,rich)
    assert rich[2]-rich[4]>lean[2]-lean[4]
    assert wet[2:8]==dry[2:8] and wet[11]>dry[11]
    assert not weekend.team_status(rows,wet,270000,weather_data=weather)[1][2]
    assert weekend.team_status(rows,wet,300000,weather_data=weather)[1][2]
    grid=[r[:] for r in rows]
    for r in grid:r[18]=98000
    # Due motori a Melbourne. Il primo esaurisce la durata in due giri.
    def engines(start,mix):
        trace=[0]*882
        trace[877:882]=[1,start,100,100,100]
        result=native.weekend(a.lap_data,0,2,42,grid,monitor=trace,mix=[mix,34])
        return trace,{r[0]:r[2] for r in result}
    first,second=grid[0][1],grid[1][1]
    trace,completed=engines(100,64)
    assert completed[first]==2 and trace[882+first]==2000 and trace[878]==0,(completed,trace[877:])
    assert trace[879]==round(100-100*completed[second]*a.tracks[0][1]/600000)
    trace,completed=engines(1,34)
    assert completed[first]==1 and trace[882+first]==2000 and trace[878]==0
    race=native.weekend(a.lap_data,0,2,42,grid,weather=weather)
    stops={r[0]:r[3] for r in race}
    assert any(stops.get(r[1],0)>r[17] for r in grid[2:])
    def simulate(seed,style,start):
        trace=[0]*308
        trace[0]=style
        trace[197]=3600000
        trace[198:220]=[start]*22
        result=native.weekend(a.lap_data,0,0,seed,rows,stint=[3,3],monitor=trace)
        return trace,next(r[1] for r in result if r[0]==a.pair[0])
    clear,base=simulate(7,0,1200000)
    assert not clear[243] and base
    for start in range(0,20001,1000):
        busy,lap=simulate(7,0,start)
        if busy[243]:break
    assert busy[243]>0 and lap==base+busy[243]
    print('Traffico',base,lap)
    def risk(seed):
        x=(seed^((a.pair[0]+1)*2654435761)^(2*2246822519))&0xffffffff
        return (((x^(x>>16))*3266489917)&0xffffffff)%1000000
    seed=next(i for i in range(100000) if risk(i)<10000)
    crash,lap=simulate(seed,100,1200000)
    assert crash[306]==2 and not lap
    assert simulate(seed,0,1200000)[0][306]==0
    click('tactic');click('wait_track')
    a.refresh();a.start(0)
    assert a.cargo['wait_ms']==60000
    click('tactic')
    for _ in range(58):a.action('wait_track',0)
    click('live');click('finish_live')
    w=a.weekends['0']
    assert w['elapsed']['0']==weekend.LIMITS[0] and w['events']['0']==[1,1]
    a.render(1280,720)
    assert not any(b[-1][0]=='repeat' for b in a.buttons)
    click('calendar');click('tactic');click('live')
    assert a.samples[196]==0
    print('Attesa, incidente, scadenza e nuova sessione OK')
    click('finish_live');click('calendar');click('tactic')
    for _ in range(weekend.LIMITS[2]//60000-4):a.action('wait_track',0)
    click('start_driver',0);click('start_driver',1)
    assert a.targets==[3,2],a.targets
    click('finish_live')
    assert w['events']['2']==[0,1] and weekend.elapsed(w,2)==weekend.LIMITS[2]
    print('Scadenza individuale delle uscite sfalsate OK')

    a.start();a.seed=1997
    a.action('tick',0);a.action('tick',0);a.action('room',2);a.action('load_page',0)
    click('depart');click('arrive');click('tactic')
    for _ in range(14):a.action('laps',1)
    assert a.cargo['practice']==[12,3]
    click('start_driver',0);click('finish_live')
    click('repeat')
    assert weekend.program(a.weekends['0'],a.cargo,0)==[0,3]
    a.render(1280,720)
    assert not any(b[-1]==('start_driver',0) for b in a.buttons)
    for _ in range(7):a.action('laps',3)
    click('start_driver',1)
    assert a.targets==[0,10] and not weekend.can_join(a,0)
    a.refresh();a.start(0)
    assert a.targets==[0,10]
    click('finish_live')
    w=a.weekends['0']
    assert weekend.lap_limits(w,a.cargo,0)==[0,2]
    assert not weekend.can_repeat(w,a.cargo,0)
    a.render(1280,720)
    assert not any(b[-1][0]=='repeat' for b in a.buttons)
    click('calendar');click('tactic')
    assert weekend.lap_limits(w,a.cargo,1)==[12,12]
    for _ in range(9):a.action('laps',3)
    click('live');click('next_lap');click('next_lap');click('pit_setup',0)
    for _ in range(12):a.action('pit_laps',1)
    assert weekend.program(w,a.cargo,1)==[9,12]
    click('start_driver',0);click('finish_live')
    assert weekend.lap_limits(w,a.cargo,1)==[0,0]
    assert weekend.lap_limits(w,a.cargo,4)==[12,12]
    print('Limite libere, rientro, ripresa e nuova sessione OK')
