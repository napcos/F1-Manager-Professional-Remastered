"""Weekend 1997. Appuntamenti e classifiche per sessione."""
import native,prove,treni
from PIL import ImageDraw
from classic import menu_bar,italic

SESSION_KEYS=('0','fp2','fp3','1','warmup','2')
NAMES=('Libere 1','Libere 2','Libere 3','Qualifica','Warm-up','Gara')

# Durate provvisorie, in millisecondi.
LIMITS=tuple(m*60000 for m in (60,60,45,60,30))

def climate_seed(a,gp):
    return (a.seed+a.season.today.year+3*gp)&0xffffffff

def weather(a,gp,w,n):
    # Due turni per giornata. In attesa degli orari DOS, senza pausa fra i turni.
    seed=(w or {}).get('climate_seed',climate_seed(a,gp))
    return native.climate(a.climate,gp,(seed+n//2)&0xffffffff),LIMITS[n-1] if n%2 else 0

def reading(series,ms):
    data,base=series
    i=5*min(111,(base+ms)//259460)
    state,air,track,humidity,rain=data[i:i+5]
    return state,air*64//100,track,humidity,rain

def elapsed(w,n):
    return (w or {}).get('elapsed',{}).get(str(n),0)

def duration(trace,i,laps):
    return sum(trace[98*i+2:98*i+2+3*min(laps,32):3])

def clock(ms):
    sec=max(0,ms+999)//1000
    return f'{sec//60:02}:{sec%60:02}'

def field(a,w,n):
    import random
    gp=a.cargo['gp']
    trace=[0]*308
    trace[196]=elapsed(w,n)+a.cargo.get('wait_ms',0)
    trace[197]=LIMITS[n]
    rng=random.Random((a.seed<<10)+gp*8+n)
    trace[198:220]=[rng.randrange(0,LIMITS[n]//4) for _ in range(22)]
    return trace

def team_status(rows,trace,now,racks=None,weather_data=None):
    # La spia segnala le auto in pista. La gomma resta visibile anche ai box.
    status=[]
    for j in range(12):
        pair=rows[2*j:2*j+2]
        wet=any(row[5]==5 for row in pair)
        if j==0 and racks:
            wet=any(r['types'][r['plan'][0]-1]==5 for r in racks)
        active=0
        if j:
            start=748+12*(j-1)
            if weather_data:
                # Si conserva la scelta fatta all'ultima uscita, anche a pista cambiata.
                wet=False
                for car in (start,start+6):
                    last=max((trace[k] for k in range(car,car+6,2) if trace[k+1] and trace[k]<=now),default=0)
                    wet|=reading(weather_data,last)[0]==3
            for car in (start,start+6):
                active+=any(trace[k]<=now<trace[k+1] for k in range(car,car+6,2))
        status.append((pair[0][0],active,wet))
    return status

def forecast(a,w,n,rows):
    gp=a.cargo['gp']
    phase=int(n==3)
    seed=treni.session_seed(a.seed,gp,w or {},phase,SESSION_KEYS[n])
    climate=weather(a,gp,w,n)
    key=(seed,gp,n,a.team,climate,tuple(tuple(r) for r in rows[2:]))
    if getattr(a,'forecast_key',None)!=key:
        t=field(a,w,n)
        native.weekend(a.lap_data,gp,phase,seed,rows,stint=[0,0],monitor=t,weather=climate)
        a.forecast_key=key
        a.forecast_trace=t
    return a.forecast_trace

def tables(w):
    if not w:return {}
    t=dict(zip((0,3,5),w['sessions']))
    t.update({int(k):v for k,v in w.get('extra',{}).items()})
    if 'partial' in w:t[3]=w['partial']
    return t

def stage(w):
    if w and 'repeat' in w:return w['repeat']
    if w and 'partial' in w:return 3
    return max(tables(w),default=-1)+1

def remaining(w):
    return [12-sum(run[i] for run in w.get('runs',[])) for i in range(2)]

def plan(w):
    return w.get('plan',[v if v>=3 else 0 for v in remaining(w)])

def entry(a,gp):
    return a.weekends.get(str(gp))

def prepare(a,gp):
    rows=[]
    for team in [a.team]+[i for i in range(12) if i!=a.team][:11]:
        for car,driver in enumerate(a.pair if team==a.team else a.pairs[team]):
            if team==a.team:
                setup=list(a.setups.get(str(gp*2+car),prove.BASE))
                source=car
                if a.cargo and a.cargo['away']:
                    import partenza
                    source=partenza.seats(a)[car]
                    tyres=a.cargo['tyres'][car]
                    if not tyres[setup[3]-1]:setup[3]=1+tyres[:4].index(max(tyres[:4]))

                score=prove.parts(a,source)
            else:
                score=[0]*9
                setup=[25+5*((gp+team)%4),30+5*(team%3),9,2,100,0]
            rows.append([team,driver,*setup,*score,1+(team+car+gp)%2,0,*native.profile(a.rivals[team])])
    wet=reading(weather(a,gp,None,0),0)[0]==3
    for row in rows:
        row[7]=int(wet)
        if row[7]:row[5]=5
    return dict(rows=rows,sessions=[],climate_seed=climate_seed(a,gp))

def restore(data):
    if not isinstance(data,dict):raise ValueError('Archivio GP')
    for key,w in data.items():
        if key not in {str(i) for i in range(17)} or not isinstance(w,dict):raise ValueError('GP')
        if type(w.get('climate_seed',0))!=int or not 0<=w.get('climate_seed',0)<=0xffffffff:raise ValueError('Clima GP')
        if type(w.get('race_ms',0))!=int or not 0<=w.get('race_ms',0)<=40000000:raise ValueError('Durata gara')
        rows=w.get('rows');sessions=w.get('sessions')
        if not isinstance(rows,list) or len(rows)!=24 or not isinstance(sessions,list) or not 1<=len(sessions)<=3:
            raise ValueError('Weekend incompleto')
        for r in rows:
            if not isinstance(r,list) or len(r) not in (19,22) or any(type(v)!=int for v in r) or not (0<=r[0]<19 and 0<=r[1]<59 and r[17] in (1,2) and 0<=r[18]<4000000):
                raise ValueError('Iscritto non valido')
            if len(r)==22 and not (400000<=r[19]<=800000 and 0<r[20]<=100000 and 0<r[21]<=200000):
                raise ValueError('Profilo vettura non valido')
            if not all(lo<=v<=hi for v,(lo,hi,_) in zip(r[2:8],(*prove.LIMITS[:4],(0,100,1),prove.LIMITS[5]))) or not all(-100-101**3*81*16<v<=-100 or -10<=v<=15 or (0<=v<1024*65*65 and v%1024<=655 and v%32<=15) for v in r[8:17]):
                raise ValueError('Assetto non valido')
        ids={r[1] for r in rows}
        if len(ids)!=24:raise ValueError('Piloti duplicati')
        extra=w.get('extra',{})
        if type(extra)!=dict or set(extra)-{'1','2','4'} or ('2' in extra and '1' not in extra) or ('4' in extra and len(sessions)<2):raise ValueError('Appuntamenti')
        if 'pit_times' in w:
            times=w['pit_times']
            if (len(sessions)!=3 or type(times)!=list or len(times)!=2 or
                    any(type(v)!=list or len(v)!=3 or any(type(x)!=int or not 0<=x<=40000000 for x in v)
                        or v[2]>v[1] for v in times)):raise ValueError('Tempi box')
        retired=w.get('retired',{})
        if type(retired)!=dict or any(k not in {str(i) for i in ids} or v not in (2000,3000) for k,v in retired.items()):raise ValueError('Ritiri GP')
        timers=w.get('elapsed',{})
        if type(timers)!=dict or any(k not in ('0','1','2','3','4') or type(v)!=int or not 0<=v<=LIMITS[int(k)] for k,v in timers.items()):raise ValueError('Cronometro')
        events=w.get('events',{})
        if type(events)!=dict or any(k not in ('0','1','2','3','4') or type(v)!=list or len(v)!=2 or any(type(x)!=int or x not in (0,1,2) for x in v) for k,v in events.items()):raise ValueError('Eventi')
        reports=w.get('reports',{})
        if type(reports)!=dict:raise ValueError('Rapporti box')
        for k,records in reports.items():
            if k not in ('0','1','2','3','4') or type(records)!=list:raise ValueError('Uscite')
            for rec in records:
                if type(rec)!=list or len(rec)!=10 or any(type(v)!=int or not 0<=v<=100000000 for v in rec):raise ValueError('Serbatoio')
        waiting=w.get('waiting',{})
        if type(waiting)!=dict or set(waiting)-{'practice','loaded','requested'}:raise ValueError('Attesa box')
        for k,v in waiting.items():
            if type(v)!=list or len(v)!=2 or any(type(x)!=int or not (3 if k=='practice' else 1)<=x<=32 for x in v):
                raise ValueError('Programma box')
        runs=w.get('runs',[])
        if type(runs)!=list or len(runs)>24:raise ValueError('Uscite')
        for run in runs+[w.get('plan',[0,0])]:
            if type(run)!=list or len(run)!=2 or any(type(v)!=int or not 0<=v<=12 for v in run):raise ValueError('Giri')
        if any(v in (1,2) for v in w.get('plan',[])):raise ValueError('Programma')
        if any(v>r for v,r in zip(w.get('plan',[0,0]),remaining(w))):raise ValueError('Limite qualifica')
        if 'partial' in w and (len(sessions)!=1 or '2' not in extra):raise ValueError('Qualifica')
        if 'repeat' in w and (type(w['repeat'])!=int or w['repeat'] not in (0,1,2,4) or w['repeat']!=max(tables(w))):raise ValueError('Ripetizione')
        for index,table in tables(w).items():
            phase=(0,0,0,1,0,2)[index]
            if not isinstance(table,list) or not 1<=len(table)<=24:raise ValueError('Classifica')
            for line in table:
                if not isinstance(line,list) or len(line)!=(7 if phase==2 else 3) or any(type(v)!=int or v<0 for v in line):
                    raise ValueError('Risultato non valido')
            expected=ids if phase<2 else {r[0] for r in sessions[1] if r[2]}
            if len(table)!=len(expected) or {r[0] for r in table}!=expected:raise ValueError('Partecipanti')
    return data

def open_gp(a,gp):
    if gp not in range(17):return
    w=entry(a,gp)
    if not w and a.season.today!=a.season.dates[gp]:return
    if not w and not (a.cargo and a.cargo['away'] and a.cargo['gp']==gp):
        import partenza
        return partenza.enter(a)
    a.gp_index=gp
    a.gp_view=max(tables(w),default=-1)
    a.gp_page=0
    a.screen='weekend'

def lap_limits(w,c,step):
    # Il manuale include il warm-up tra le libere. I rapporti dei rientri
    # individuali passano nell'archivio della sessione solo a fine uscita.
    if step==3:
        left=remaining(w)
    else:
        reports=(w or {}).get('reports',{}).get(str(step),[])
        left=[12-sum(r[8+i] for r in reports) for i in range(2)]
    for i,_,tank,*_ in c.get('pit_runs',[]):left[i]-=tank[8+i]
    return [max(0,v) for v in left]

def program(w,c,step):
    if step==3:return plan(w)
    left=lap_limits(w,c,step)
    return [min(n,limit) if limit>=3 else 0
            for n,limit in zip(c.get('practice',[3,3]),left)]

def can_repeat(w,c,n):
    return (n in (0,1,2,4) and stage(w)==n+1 and elapsed(w,n)<LIMITS[n]
            and n not in c.get('skip',[]) and max(lap_limits(w,c,n))>=3)

def pit_limit(a,i):
    w=entry(a,a.cargo['gp'])
    return lap_limits(w,a.cargo,stage(w))[i]

def can_service(a,i):
    c=a.cargo
    if i not in (0,1) or 'solo' in c:return False
    if 'parked' in c:return c['parked']==i
    now,laps=progress(a)
    return (a.samples[196]+now<a.samples[197] and a.targets[i] and
            not a.samples[306+i] and not a.tank[6+i] and
            laps[i]==len(crossings(a,i)) and laps[1-i]<len(crossings(a,1-i)) and
            pit_limit(a,i)-laps[i]>=3)

def service(a,i):
    import partenza
    c=a.cargo
    if 'parked' not in c:
        now,_=progress(a)
        w=entry(a,c['gp'])
        step=stage(w)
        # Registra solo l'auto rientrata. La proiezione del compagno rimane provvisoria.
        trial=simulation(a)
        result,tank,hist=action(trial,'gp_run',step,'pit')
        treni.init(a,(w or prepare(a,c['gp']))['rows'])
        c['sets'][i]=trial.cargo['sets'][i]
        best=next(r[1] for r in result if r[0]==a.pair[i])
        tank[1-i::2]=[0]*5
        h=hist[i]
        c.setdefault('pit_runs',[]).append([i,best,tank,h['plan'][0],h['before'],h['after']])
        if 'brake_log' in c:c['brake_log'][i]=[]
        c['parked']=i
        c['live'][1+i]=0
        c['prior_ms']=a.samples[881-i]
        c['stagger']=[i,now,now]
        if step==3:
            v=plan(w)[:]
            v[i]=min(v[i],pit_limit(a,i))
            w['plan']=v
        live(a,resume=True)
    a.setup_origin='monitor_gp'
    a.route_gp=False
    a.boxcar=partenza.seats(a)[i]
    a.screen='setup_gp'

def simulation(a):
    import copy
    trial=copy.copy(a)
    trial.weekends=copy.deepcopy(a.weekends)
    trial.cargo=copy.deepcopy(a.cargo)
    trial.screen='ufficio_gp'
    return trial

def pitwall(a,cmd,n=0):
    c=a.cargo
    a.gp_index=c['gp']
    if stage(entry(a,a.gp_index))!=5:return
    if cmd=='wall':
        import partenza,sinistri
        rows=entry(a,a.gp_index)['rows']
        if any(rows[i][18] and sinistri.faults(a,car) for i,car in enumerate(partenza.seats(a))):
            partenza.action(a,'service_gp',0)
            a.box_notice='Ripara la vettura o assegna la riserva'
            return
        c['wall']=[c.get('style',[0,0])[:]]
    orders=c['wall']
    if cmd=='wall_style' and n in range(4):
        i,j=divmod(n,2)
        if a.telemetry[400+10*i]!=1 or a.telemetry[852]:return
        orders[-1][i]=max(-100,min(100,orders[-1][i]+20*(2*j-1)))
        a.store()
        return
    if cmd=='wall_finish':
        a.screen='ufficio_gp'
        return action(a,'gp_run',5)
    if cmd=='wall_next' and not a.telemetry[852]:
        orders.append(orders[-1][:])
    elif cmd not in ('wall','resume_wall'):return
    a.telemetry=action(simulation(a),'gp_run',5,True)
    a.screen='monitor_gp'
    a.store()

def live(a,resume=False,driver=None):
    c=a.cargo
    a.gp_index=c['gp']
    w=entry(a,a.gp_index)
    step=stage(w)
    if step>=5 or step in c.get('skip',[]):return
    if not resume:
        if driver is not None:
            import partenza,sinistri
            totals=program(w,c,step)
            if driver not in (0,1) or not totals[driver] or sinistri.faults(a,partenza.seats(a)[driver]):return
            c['solo']=driver
        c['live']=[1,0,0]
    trial=simulation(a)
    a.samples,a.tank,a.targets=action(trial,'gp_run',step,True)
    a.screen='monitor_gp'
    a.store()

def crossings(a,i):
    """Passaggi sul traguardo in ms dal via della prima auto."""
    end=a.cargo['live'][i+1] or a.targets[i]
    offset=a.samples[880+i]
    return [offset+duration(a.samples,i,k) for k in range(1,min(end,a.tank[8+i])+1)]

def progress(a):
    c=a.cargo
    if 'stagger' in c:
        now=c['stagger'][2]
        return now,[sum(t<=now for t in crossings(a,i)) for i in range(2)]
    state=c['live']
    laps=[min(state[0],state[i+1] or a.targets[i]) for i in range(2)]
    return max(duration(a.samples,i,k) for i,k in enumerate(laps)),laps

def can_join(a,i):
    import partenza,sinistri
    c=a.cargo
    if i not in (0,1) or (c.get('solo')!=1-i and c.get('parked')!=i):return False
    now,laps=progress(a)
    if not now or a.samples[196]+now>=a.samples[197]:return False
    if laps[1-i]>=len(crossings(a,1-i)):return False
    w=entry(a,c['gp'])
    return bool(program(w,c,stage(w))[i]) and not sinistri.faults(a,partenza.seats(a)[i])

def advance(a,cmd,n):
    c=a.cargo
    state=c['live']
    now,laps=progress(a)
    if cmd=='brakes' and n in range(95):
        import partenza
        log=c.setdefault('brake_log',[[],[]])
        for i,car in enumerate(partenza.seats(a)):
            elapsed_ms=now-a.samples[880+i]
            if not a.targets[i] or elapsed_ms<=0:continue
            seq=log[i]
            if not seq:seq.append([0,partenza.brakes(c,car)])
            if seq[-1][0]==elapsed_ms:seq.pop()
            if seq[-1][1]!=n:seq.append([elapsed_ms,n])
        c['brakes']={str(car):n for car in range(3)}
        return live(a,resume=True)
    if cmd=='pit_setup' and can_service(a,n):return service(a,n)
    if cmd=='start_driver' and can_join(a,n):
        c.pop('solo',None)
        c.pop('parked',None)
        c['stagger']=[n,now,now]
        return live(a,resume=True)
    if cmd=='recall' and n in (0,1) and laps[n]<a.targets[n] and not state[n+1]:
        state[n+1]=max(2,laps[n]+1)
    elif cmd=='next_lap':
        if 'stagger' in c:
            upcoming=[t for i in range(2) for t in crossings(a,i) if t>now]
            if upcoming:c['stagger'][2]=min(upcoming)
        else:state[0]+=1
    elif cmd!='finish_live':return
    if 'stagger' in c:
        done=all(t<=c['stagger'][2] for i in range(2) for t in crossings(a,i))
    else:
        ends=[state[i+1] or a.targets[i] for i in range(2)]
        done=all(state[0]>=end or (a.tank[6+i] and state[0]>a.tank[8+i]) for i,end in enumerate(ends))
    if cmd=='finish_live' or done:
        a.screen='ufficio_gp'
        return action(a,'gp_run',stage(entry(a,c['gp'])))
    a.store()

def action(a,cmd,n,preview=False):
    gp=a.gp_index
    w=entry(a,gp)
    phase=len(w['sessions']) if w else 0
    if cmd=='repeat' and a.cargo and a.cargo['away'] and w and can_repeat(w,a.cargo,n):
        w['repeat']=n
        a.cargo.update(w.pop('waiting',{}))
        a.screen='tattica_gp';a.store();return
    if cmd=='calendar':
        a.screen='ufficio_gp' if a.cargo and a.cargo['away'] and phase<3 else 'calendar'
        return
    if cmd=='gp_page':a.gp_page=n;return
    if cmd=='gp_view' and n in tables(w):
        a.gp_view=n;a.gp_page=0;return
    if a.season.today!=a.season.dates[gp]:return
    if cmd=='gp_stop' and phase==2 and n in (0,1):
        row=w['rows'][n];row[17]=3-row[17];a.store()
    if cmd!='gp_run' or a.screen!='ufficio_gp' or stage(w)!=n or n>=6:return
    import partenza
    import sinistri
    if not w:w=prepare(a,gp)
    c=a.cargo
    phase=(0,0,0,1,0,2)[n]
    for i,car in enumerate(partenza.seats(a)):
        w['rows'][i][2:5]=a.setups.get(str(2*gp+i),prove.BASE)[:3]
        w['rows'][i][8:17]=prove.parts(a,car)
    skip=n in c.get('skip',[])
    stint=program(w,c,n) if n<5 and not skip else [3,3]
    if skip and a.engineers.heads[4] is None:stint=[0,0]
    if n<5:
        stint=[0 if sinistri.faults(a,car) else stint[i] for i,car in enumerate(partenza.seats(a))]
        if 'parked' in c:stint[c['parked']]=0
        if 'solo' in c:stint[1-c['solo']]=0
    elif any(sinistri.faults(a,car) and w['rows'][i][18] for i,car in enumerate(partenza.seats(a))):
        partenza.action(a,'service_gp',0)
        a.box_notice='Ripara la vettura o assegna la riserva'
        return
    key=SESSION_KEYS[n]
    tank=list(c.get('loaded',stint) if not skip else stint)
    state=c.get('live',[0,0,0])
    monitor=field(a,w,n) if n<5 else [0]*882
    if 'stagger' in c:
        driver,delay,_=c['stagger']
        monitor.extend([0]*(882-len(monitor)))
        monitor[880+driver]=delay
        monitor[881-driver]=c.get('prior_ms',0)
    for i in range(2):
        monitor[98*i]=c.get('style',[0,0])[i]
        monitor[98*i+1]=min(state[i+1],stint[i])
        if n==5:
            car=partenza.seats(a)[i]
            monitor[878+i]=sinistri.condition(a,sinistri.key(a,car,9))
            monitor[880+i]=min(sinistri.condition(a,sinistri.key(a,car,t)) for t in (*sinistri.TYPES,9))
    if n==5:
        monitor[870:875]=[row[0] for row in a.crew[15:20]]
        monitor[875:877]=[a.finance.department_data[a.team][0],1]
        monitor[877]=1
    completed=c.get('pit_runs',[])
    if n==3:
        for i,best,*_ in completed:
            row=w['rows'][i]
            if best and (not row[18] or best<row[18]):row[18]=best
    w.setdefault('climate_seed',climate_seed(a,gp))
    climate=weather(a,gp,w,n)
    wet=reading(climate,monitor[196])[0]==3
    for idx,row in enumerate(w['rows']):
        row[7]=int(wet)
        if idx>=2:row[5]=5 if wet else 2
    if n==5 and 'wall' in c:
        orders=c['wall']
        monitor[850:852]=[3751,len(orders)-1 if preview else -1]
        for lap in range(a.tracks[gp][0]):
            monitor[2*lap:2*lap+2]=orders[min(lap,len(orders)-1)]
    result=treni.run(a,w,phase,key,stint,tank,monitor,climate)
    if n==5 and 'wall' in c:
        if preview:return monitor
        w['race_orders']=c.pop('wall')
    if n<5:
        stint=[tank[8+i] if monitor[306+i] else v for i,v in enumerate(stint)]
        if preview=='pit':return result,tank,w['tyre_history'][key]
        if preview:return monitor,tank,stint
        if completed:
            history=w['qual_history'] if n==3 else w['practice_history'][key]
            for i,best,report,number,before,after in completed:
                pair=[None,None]
                pair[i]=dict(plan=[number],before=before,after=after)
                history.insert(-1,pair)
                w.setdefault('reports',{}).setdefault(str(n),[]).append(report)
                if n==3:w.setdefault('runs',[]).append(report[8:10])
                elif best:
                    line=next(r for r in result if r[0]==a.pair[i])
                    line[1]=min(line[1] or best,best)
            if n!=3:result.sort(key=lambda r:r[1] or 10**9)
            for k in ('pit_runs','prior_ms','parked'):c.pop(k,None)
        for i,car in enumerate(partenza.seats(a)):
            if monitor[306+i]==2:
                sinistri.crash(a,car,a.seed+gp*101+n*13+i+monitor[196])
        end=monitor[196]+max(monitor[880+i]+duration(monitor,i,32) for i in range(2))
        w.setdefault('elapsed',{})[str(n)]=min(LIMITS[n],end)
        w.setdefault('events',{})[str(n)]=monitor[306:308]
        c.pop('wait_ms',None)
    c.pop('stagger',None)
    solo=c.pop('solo',None)
    c.pop('live',None)
    c.pop('brake_log',None)
    w.pop('waiting',None)
    stint=[min(state[i+1] or v,v) for i,v in enumerate(stint)]
    if 'repeat' in w:
        previous={r[0]:r[1] for r in tables(w)[n]}
        for r in result:
            best=previous[r[0]]
            if best and (not r[1] or best<r[1]):r[1]=best
        result.sort(key=lambda r:r[1] or 10**9)
        del w['repeat']
        if n==0:w['sessions'].pop()
    if n<5:
        w.setdefault('reports',{}).setdefault(str(n),[]).append(tank)
        saved={k:c.pop(k) for k in ('practice','loaded','requested') if k in c}
        if solo is not None and n!=3 and elapsed(w,n)<LIMITS[n]:
            w['waiting']=saved
    if n==3:
        times={r[0]:r[1] for r in result}
        for row in w['rows']:row[18]=times[row[1]]
        old_plan=plan(w)[:]
        w.pop('plan',None)
        if any(stint):
            charged=[min(v,tank[8+i]+1) if tank[6+i] else v for i,v in enumerate(stint)]
            w.setdefault('runs',[]).append(charged)
        if any(stint) and max(remaining(w))>=3 and elapsed(w,n)<LIMITS[n]:
            # Durante la qualifica mostra solo i passaggi già completati.
            now=elapsed(w,n)
            rivals={}
            for j,row in enumerate(w['rows'][2:]):
                start=308+20*j
                rivals[row[1]]=min((monitor[k+1] for k in range(start,start+20,2)
                                    if 0<monitor[k]<=now),default=0)
            for line in result:
                if line[0] in rivals:line[1]=rivals[line[0]]
                line[2]=0
            result.sort(key=lambda r:r[1] or 10**9)
            w['partial']=result
            if solo is not None:
                next_plan=plan(w)
                next_plan[1-solo]=old_plan[1-solo]
                w['plan']=next_plan
                for k,v in saved.items():
                    v[solo]=next_plan[solo] or 3
                    c[k]=v
        else:w.pop('partial',None)
    if n in (1,2,4):w.setdefault('extra',{})[str(n)]=result
    elif 'partial' not in w:w['sessions'].append(result)
    if n==5:
        w['race_ms']=monitor[863]
        w['pit_times']=[monitor[864:867],monitor[867:870]]
        sinistri.race_end(a,w,result,monitor,gp,partenza.seats(a))
        w['transport']=c
        a.cargo=None
    a.weekends[str(gp)]=w
    import forniture
    import risultati
    risultati.finish(a,gp)
    forniture.update(a)
    open_gp(a,gp)
    a.store()

def draw(a,W,H):
    gp=a.gp_index
    w=entry(a,gp) or prepare(a,gp)
    sessions=w['sessions'];phase=len(sessions)
    view=a.gp_view
    out=a.skin.wide(W,H)
    d=ImageDraw.Draw(out)
    u=min(W/1440,H/810)
    def xy(x,y):return round(W/2+(x-720)*u),round(H/2+(y-405)*u)
    def rect(x,y,b,h):return (*xy(x,y),*xy(x+b,y+h))
    gold='#ffcb66'
    def text(x,y,label,size=19,color='white',width=380,anchor='lm'):
        fs=max(7,round(size*u))
        while fs>7 and italic(fs).getlength(label)>width*u:fs-=1
        d.text(xy(x,y),label,font=italic(fs),fill=color,anchor=anchor,stroke_width=1,stroke_fill='#0a0911')
    def btn(x,y,b,h,label,cmd,n=0,on=False):
        l,t,r,z=rect(x,y,b,h)
        im=menu_bar(r-l,z-t,on,False)
        out.paste(im,(l,t),im)
        text(x+b/2,y+h/2,label,20,gold if on else 'white',b-18,'mm')
        a.buttons.append((l,t,r,z,(cmd,n)))
    a.skin.panel(out,rect(42,34,1356,742))
    text(70,80,f'GP {gp+1:02}   /   '+a.pages[0][gp],32,gold,610)
    laps=a.tracks[gp][0]
    ms=w.get('race_ms',0) if view==5 else elapsed(w,view)
    wet=reading(weather(a,gp,w,max(0,view)),ms)[0]==3 if 'climate_seed' in w else w['rows'][0][7]
    text(735,80,f'{laps} giri   •   '+('Pista bagnata' if wet else 'Pista asciutta'),21)
    btn(1135,53,228,52,'‹  Ufficio gara' if a.cargo and a.cargo['away'] else '‹  Calendario','calendar')
    for i,name in enumerate(NAMES):
        if i in tables(w):btn(70+122*i,123,116,44,name,'gp_view',i,i==view)
    rows={r[1]:r for r in w['rows']}
    own=[r[1] for r in w['rows'][:2]]
    table=tables(w)[view] if phase else [[r[1]] for r in w['rows']]
    if not phase:text(70,145,'ISCRITTI   /   Vetture al circuito.',21,gold,730)
    if len(table)>12:btn(814,123,171,44,f'Pagina {1+a.gp_page} / 2   ›','gp_page',1-a.gp_page)
    for x,label in [(75,'POS'),(144,'PILOTA'),(436,'SQUADRA'),(660,'TEMPO' if phase else 'GOMME'),(850,['','','','107%','','BOX'][view] if phase else 'ALI')]:
        text(x,202,label,17,gold)
    for i,line in enumerate(table[a.gp_page*12:a.gp_page*12+12],a.gp_page*12):
        y=239+i%12*40
        driver=line[0];r=rows[driver]
        color=gold if driver in own else 'white'
        if driver in own:d.rectangle(rect(66,y-18,920,37),fill='#522769')
        if view==5:
            time=prove.clock(line[1]/1000) if line[1] else ('+1 giro' if laps-line[2]==1 else f'+{laps-line[2]} giri')
            time={2000:'Guasto',3000:'Incidente'}.get(w.get('retired',{}).get(str(driver)),time)
            extra=f'{line[3]}  /  {line[4]/1000:.2f} s'
        elif phase:
            time=prove.clock(line[1]/1000) if line[1] else 'Senza tempo'
            extra=('Ammesso' if line[2] else 'Escluso') if view==3 and 'partial' not in w else ''
        else:
            time='Pioggia' if r[5]==5 else f'Slick {r[5]}'
            extra=f'{r[2]}° / {r[3]}°'
        for x,label,width in [(78,str(i+1),52),(144,a.drivers[driver],270),(436,a.teams[r[0]],205),(660,time,178),(850,extra,135)]:
            text(x,y,label,19,color,width)
    a.skin.panel(out,rect(1004,122,362,545))
    text(1026,162,'LA TUA SQUADRA',22,gold)
    for i,driver in enumerate(own):
        y=214+184*i
        text(1026,y,a.drivers[driver],21,'white',306)
        pos=next((k+1 for k,r in enumerate(table) if r[0]==driver),None)
        text(1026,y+38,('Posizione '+str(pos) if pos else 'Non qualificato') if phase else f'Vettura {i+1}',18,gold)
        if phase==2 and view==3 and a.season.today==a.season.dates[gp]:
            if next(r[2] for r in sessions[1] if r[0]==driver):
                stops=rows[driver][17]
                btn(1020,y+65,326,45,'1 sosta   ⇄' if stops==1 else '2 soste   ⇄','gp_stop',i)
                text(1026,y+136,'Box a fine giro  '+' / '.join(str(j*laps//(stops+1)) for j in range(1,stops+1)),17)
        reports=w.get('reports',{}).get(str(view),[])
        reason=w.get('events',{}).get(str(view),[0,0])[i]
        note=('Rientro ai box','Tempo scaduto','Incidente')[reason]
        if reports and phase==2 and view==3:
            tank=reports[-1]
            if tank[6+i] or reason:text(1026,y+160,'Serbatoio vuoto' if tank[6+i] else note,16,gold)
        if reports and phase<3 and not (phase==2 and view==3):
            tank=reports[-1]
            if tank[2+i]:
                text(1026,y+80,f'Benzina   {tank[2+i]/10000:.1f} → {tank[4+i]/10000:.1f} L',17)
                text(1026,y+115,f'{tank[8+i]} giri   '+('Serbatoio vuoto' if tank[6+i] else note),17,gold)
            else:text(1026,y+80,'Nessuna uscita',17)
        if phase==3:
            res=next((r for r in sessions[2] if r[0]==driver),None)
            if res:
                text(1026,y+69,'Giro migliore   '+prove.clock(res[5]/1000),17)
                text(1026,y+96,f'Soste  {res[3]}    Totale box  {res[4]/1000:.2f} s',17)
                if res[3] and 'pit_times' in w:
                    wait,last,best=w['pit_times'][i]
                    text(1026,y+123,f'Ultima {last/1000:.2f} s   Migliore {best/1000:.2f} s',16,width=315)
                    text(1026,y+150,f'Attesa piazzola   {wait/1000:.2f} s',16,gold if wait else 'white')
    if phase<3 and a.cargo and a.cargo['away']:
        if can_repeat(w,a.cargo,view):
            btn(1020,589,158,52,'Gomme','tyres')
            btn(1184,589,162,52,'Altra uscita','repeat',view)
        else:btn(1020,589,326,52,'Tipi di gomme','tyres')
    else:text(1026,618,f'Simulazione {a.season.today.year}',18,gold)
    if 0<=view<5:text(74,727,'Tempo residuo   '+clock(LIMITS[view]-elapsed(w,view)),19,gold)
    elif str(gp) in a.cash.prizes:
        _,earned,bonus,title=a.cash.prizes[str(gp)]
        staff=sum(a.cash.staff_prizes.get(str(gp),[]))
        text(74,695,f'Premi personale   {staff:,}'.replace(',','.'),17,gold,850)
        text(74,727,f'Incassi {earned:,}    •    Punti {bonus:,}    •    Titolo {title:,}'.replace(',','.'),18,gold,855)
    else:text(74,727,'Classifiche disponibili nel calendario',18,'white',855)
    if phase<3 and a.season.today==a.season.dates[gp]:
        btn(1005,697,360,57,'Appuntamenti','calendar',0,True)
    else:btn(1005,697,360,57,'Torna al calendario','calendar')
    return out
