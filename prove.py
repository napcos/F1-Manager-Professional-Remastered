"""Simulazione libera e collaudo dei progetti in pista."""
import native
from production import warehouse,latest,begin_design
import tecnica,sinistri,forniture
from balance import amount

BASE=(30,30,9,2,100,0)
LIMITS=((0,90,5),(0,90,5),(1,17,1),(1,5,1),(10,100,10),(0,1,1))

def restore(a,settings):
    a.setups=settings.get('setups',{})
    if not isinstance(a.setups,dict):raise ValueError('Assetti non validi')
    for key,row in a.setups.items():
        if key not in {str(i) for i in range(34)} or not isinstance(row,list) or len(row)!=6 or not all(
            type(v)==int and lo<=v<=hi for v,(lo,hi,_) in zip(row,LIMITS)):
            raise ValueError('Regolazioni non valide')
    a.test_gp=a.season.upcoming() or 0
    a.test_car=0
    a.test_result=None
    a.test_reference={}
    a.test_seat=0
    wind_action(a,'wind_reset',0)
    a.test_note=''
    a.research=settings.get('research',{})
    a.drag=settings.get('drag',{})
    valid={project(a,j) for j in range(len(a.orders))}
    if type(a.drag)!=dict or any(k not in valid or type(v)!=int or not 1<=v<=20 for k,v in a.drag.items()):
        raise ValueError('Correzione aerodinamica non valida')
    if type(a.research)!=dict or any(k not in valid or type(row)!=list or len(row)!=2 or
        any(type(n)!=int for n in row) or not 0<=row[1]<=row[0]<=160 for k,row in a.research.items()):
        raise ValueError('Esperienza progetto non valida')

def project(a,j):
    spec=a.specs[j]
    if not spec or not a.lots[j]:return None
    own,rev,grade=spec[3]
    axes=a.lot_axes[j]
    return '-'.join(map(str,[a.orders[j][1],int(own),rev,grade,*a.lots[j],*(axes if any(axes) else [])]))

def eligible(a,j):
    return project(a,j) if tecnica.valid(a.lots[j],a.rules[1][a.orders[j][1]]) else None

def development(a,i):
    u=latest(a,i)
    k=eligible(a,u.lotto) if u else None
    points,used=a.research.get(k,(0,0))
    result=None
    if k and a.dimensions[i]==a.lots[u.lotto] and a.designs[i][1]<=a.specs[u.lotto][3][1]:
        axes=a.lot_axes[u.lotto].copy()
        # Trasferimento dalla scala relativa della 0.3.49.
        if len(axes)==2:axes=[96+axes[0],96+axes[1],80,80]
        axes[2]=max(0,axes[2]-round(1.6*a.drag.get(k,0)))
        result=native.evolve(i,axes,engineer(a,0),points,used,a.priority[i],a.quota[i])
    return k,points,used,result

def upgrade(a,i):
    k,points,used,result=development(a,i)
    if not result:return
    own,rev,grade=a.specs[latest(a,i).lotto][3]
    if not begin_design(a,i,[own,rev+1,min(5,grade+1)],result):return
    a.research[k]=[points,result[1]]
    a.store()

def pilots(a):
    year=a.season.today.year
    return [a.pair[a.test_car]]+[i for role,i,start,end,*_ in sorted(a.driver_deals)
                                if role>=3 and start<=year<=end]

def quote(a):
    engine=sinistri.key(a,a.test_car,9)
    tyre=a.setups.get(key(a),BASE)[3]
    tyres,fuel,usage=native.private_run(a.tracks[a.test_gp][1],a.finance.tyre_prices[tyre-1],
                                         a.usage.get(engine,0))
    return engine,usage,[(g,v,forniture.net(a,g,v)) for g,v in ((11,tyres),(2,fuel))]

def session(a,driver):
    s=a.season
    if s.today==s.end or any(0<=(day-s.today).days<=3 for day in s.dates):
        return 'Collaudo sospeso durante la preparazione e il GP.'
    if a.cargo and (a.cargo['away'] or a.cargo['cars'][a.test_car]):
        return 'Vettura impegnata nella trasferta.'
    if sinistri.faults(a,a.test_car):
        return 'Ripara o sostituisci i pezzi danneggiati.'
    units=warehouse(a)
    keys=[]
    for uid in a.fitted[a.test_car]:
        if uid and a.lots[units[uid-1].lotto] and not eligible(a,units[uid-1].lotto):
            return 'Sostituisci i componenti fuori regolamento.'
        keys.append(eligible(a,units[uid-1].lotto) if uid else None)
    if not any(keys):return 'Monta almeno un pezzo conforme con progetto noto.'
    rows=[[int(bool(k)),*a.research.get(k,(0,0))] for k in keys]
    count,after=native.track_test(driver,a.eco.drivers[driver].intelligence,rows)
    if not count:return 'Esperienza massima raggiunta per questi pezzi.'
    if a.mail.pending(s.today):
        a.mail.open(a)
        return 'Leggi la posta prima del collaudo.'
    engine,usage,items=quote(a)
    for group,gross,_ in items:forniture.record(a,group,gross,-2-a.test_gp)
    a.usage[engine]=usage
    if usage==100:a.wear[engine]=0
    a.research.update((k,row) for k,row in zip(keys,after) if k)
    a.mail.advance(a,1)
    paid=sum(row[2] for row in items)
    return f'Pagato {amount(paid)} • Progetti {count} • Motore {100-usage}%'

def key(a):
    return str(2*a.test_gp+a.test_car)

def parts(a,car=None):
    units=warehouse(a)
    values=[]
    for uid in a.fitted[a.test_car if car is None else car]:
        score=0
        if uid:
            unit=units[uid-1]
            spec=a.specs[unit.lotto]
            if spec:
                material,_,quality,(_,rev,_)=spec
                score=min(15,2*quality+min(4,rev)+material-3)
                # I cinque bit bassi conservano il punteggio storico nei dati GP.
                drag=a.drag.get(project(a,unit.lotto),0)
                axes=a.lot_axes[unit.lotto]
                if len(axes)==4:score=native.profile_code(axes,score,drag)
                else:score+=32*drag+1024*(axes[0]+65*axes[1])
        values.append(score)
    return values

def action(a,cmd,n):
    a.test_note=''
    if cmd=='test_gp':a.test_gp=(a.test_gp+n)%17
    elif cmd=='test_car':a.test_car=1-a.test_car
    elif cmd=='test_pilot':a.test_seat=(a.test_seat+1)%len(pilots(a))
    elif cmd in ('test_run','test_day'):
        driver=pilots(a)[a.test_seat]
        args=(a.lap_data,a.team,driver,a.test_gp)
        setup=a.setups.get(key(a),BASE)
        try:
            series=native.profile(a.rivals[a.team])
            result=native.laps(*args,setup,parts(a),series)
            stock=native.laps(*args,setup,[0]*9,series)
        except ValueError:
            a.test_result=False
            return
        if cmd=='test_day':
            day=a.season.today
            a.test_note=session(a,driver)
            if a.season.today==day:
                a.test_result=None
                return
        ref=(key(a),driver)
        prev=a.test_reference.get(ref)
        a.test_result=(result,stock,prev)
        a.test_reference[ref]=result[0]
        return
    elif cmd=='test_setting':
        row=a.setups.setdefault(key(a),list(BASE))
        i=n//2
        lo,hi,step=LIMITS[i]
        row[i]=max(lo,min(hi,row[i]+(step if n%2 else -step)))
        a.store()
    elif cmd=='test_reset':
        a.setups.pop(key(a),None)
        a.store()
    a.test_result=None

def clock(t):
    m,ms=divmod(round(1000*t),60000)
    return f'{m}:{ms//1000:02d}.{ms%1000:03d}'

def draw(a,text,btn,gold,panel):
    btn(71,131,62,49,'‹','test_gp',-1)
    text(407,155,a.pages[0][a.test_gp],26,gold,'mm',510)
    btn(678,131,62,49,'›','test_gp',1)
    btn(786,131,170,49,f'Vettura {a.test_car+1}  ›','test_car')
    pool=pilots(a)
    label=('Coll. ' if a.test_seat else '')+a.drivers[pool[a.test_seat]]
    if len(pool)>1:btn(968,131,398,49,label+'  ›','test_pilot')
    else:text(1167,155,label,22,gold,'mm',380)
    x,y,s,t,c,w=a.setups.get(key(a),BASE)
    labels=('Ala anteriore','Ala posteriore','Sospensioni','Gomme','Stato iniziale','Pista')
    vals=(f'{x}°',f'{y}°',str(s),'Pioggia' if t==5 else f'Slick {t}',f'{c}%','Bagnata' if w else 'Asciutta')
    for i,(name,val) in enumerate(zip(labels,vals)):
        top=211+60*i
        text(94,top+22,name,23)
        btn(385,top,70,44,'−','test_setting',2*i)
        text(561,top+22,val,23,gold,'mm')
        btn(666,top,70,44,'+','test_setting',2*i+1)
    btn(82,597,152,51,'Ripristina','test_reset')
    btn(245,597,202,51,'Simula 3 giri','test_run',0,True)
    btn(458,597,279,51,'Collaudo • 1 giorno','test_day')
    panel(785,205,584,451)
    text(813,239,'PROVA INDIVIDUALE',22,gold)
    text(1338,239,'Pezzi montati   '+str(sum(bool(i) for i in a.fitted[a.test_car])),18,'white','rm')
    if a.test_result:
        r,stock,prev=a.test_result
        labels=['Miglior giro','Rispetto alla prova precedente','Rispetto ai pezzi di serie','Carico   /   Resistenza','Gomme residue','Massa con pilota']
        vals=[clock(r[0]),'—' if prev is None else f'{r[0]-prev:+.3f} s',f'{r[0]-stock[0]:+.3f} s',f'{r[1]:.1f}  /  {r[2]:.1f}',f'{r[3]:.0f}%',f'{r[4]:.2f} kg']
        for i,(name,val) in enumerate(zip(labels,vals)):
            text(813,298+i*48,name,19,width=340)
            text(1338,298+i*48,val,23,gold,'rm',185)
    else:
        text(1076,370,'Simula 3 giri senza spese' if a.test_result is None else 'Prova non riuscita',24,'white','mm')
    text(813,589,a.test_note or 'Il collaudo aggiorna i progetti dei pezzi montati.',18,gold,width=525)
    _,_,items=quote(a)
    tyres,fuel=(amount(row[2]) for row in items)
    text(813,621,f'Prossimo collaudo • Gomme {tyres}   Carburante {fuel}',17,width=520)

def engineer(a,department):
    who=a.engineers.heads[department]
    return a.engineers.people[who].rating if who is not None else 0

def wind_session(a):
    s=a.season
    level=engineer(a,2)
    if not level:return 'Assegna un ingegnere al reparto aerodinamica.'
    if s.today==s.end or any(0<=(day-s.today).days<=3 for day in s.dates):
        return 'Sessione sospesa durante la preparazione e il GP.'
    if a.cargo and (a.cargo['away'] or any(a.cargo['cars'][:2])):
        return 'Le vetture devono essere in sede.'
    units=warehouse(a)
    projects={}
    ids=[]
    for car in range(2):
        if sinistri.faults(a,car):return f'Ripara la vettura {car+1} prima della prova.'
        for uid in a.fitted[car]:
            k=None
            if uid:
                j=units[uid-1].lotto
                k=eligible(a,j)
                if not k and a.lots[j]:return 'Sostituisci i pezzi fuori regolamento.'
            ids.append(projects.setdefault(k,len(projects)+1) if k else 0)
    if not projects:return 'Monta un componente prodotto dalla scuderia.'
    rows=[a.research.get(k,[0,0]) for k in projects]
    gain,values=native.wind_research(a.tables,level,ids,[r[0] for r in rows])
    correction=wind_gain(a)
    scores=parts(a)
    changed=0
    for i,uid in enumerate(a.fitted[a.test_car][:8]):
        if not uid:continue
        k=eligible(a,units[uid-1].lotto)
        if not k:continue
        previous=a.drag.get(k,0)
        value=native.wind_limit(scores[i],previous,correction)
        if value>previous:
            a.drag[k]=value
            changed+=1
    if not gain and not changed:return 'Nessun altro miglioramento disponibile.'
    a.research.update((k,[v,r[1]]) for k,v,r in zip(projects,values,rows))
    day=s.today
    a.mail.advance(a,1)
    return f'{day:%d.%m.%Y}   •   +{gain} punti   •   Resistenza ridotta su {changed} progetti'

def wind_gain(a):
    level=engineer(a,2)
    if not level:return 0
    return native.department_work(a.tables,9,level,a.facilities[2],[r[0] for r in a.crew[10:15]])

def wind_action(a,cmd,n):
    if cmd=='wind_day':
        a.wind_note=wind_session(a)
        return
    a.wind_note=''
    if cmd=='wind_apply':
        row=a.setups.setdefault(key(a),list(BASE))
        row[:2]=a.wind_angles
        a.test_result=None
        a.store()
        a.wind_note='Ali salvate per questa vettura e questo circuito.'
    elif cmd=='wind_adjust' and 0<=n<4:
        i=n//2
        a.wind_angles[i]=max(0,min(90,a.wind_angles[i]+(5 if n%2 else -5)))
    elif cmd in ('wind_gp','wind_car','wind_reset'):
        if cmd=='wind_gp':a.test_gp=(a.test_gp+n)%17
        if cmd=='wind_car':a.test_car=1-a.test_car
        a.wind_angles=list(a.setups.get(key(a),BASE)[:2])

def wind_draw(a,text,btn,gold,panel):
    panel(485,136,880,522)
    btn(510,153,62,44,'‹','wind_gp',-1)
    text(763,175,a.pages[0][a.test_gp],23,gold,'mm',360)
    btn(954,153,62,44,'›','wind_gp',1)
    btn(1050,153,286,44,f'Vettura {a.test_car+1}   ›','wind_car')
    saved=a.setups.get(key(a),BASE)
    scores=parts(a)
    series=native.profile(a.rivals[a.team])
    old=native.tunnel(a.lap_data,scores,*saved[:2],series)
    new=native.tunnel(a.lap_data,scores,*a.wind_angles,series)
    for i,name in enumerate(('Ala anteriore','Ala posteriore')):
        x=512+i*425
        text(x,244,name,20)
        btn(x+158,222,62,44,'−','wind_adjust',2*i)
        text(x+270,244,f'{a.wind_angles[i]}°',22,gold,'mm')
        btn(x+319,222,62,44,'+','wind_adjust',2*i+1)
    for x,label in zip((965,1140,1310),('SALVATO','PROVA','VARIAZIONE')):
        text(x,300,label,16,gold,'rm')
    for j,label in enumerate(('Carico','Resistenza','Stabilità','Carico anteriore','Carico posteriore')):
        y=333+31*j
        text(515,y,label,19)
        text(965,y,f'{old[j]:.2f}',19,'white','rm')
        text(1140,y,f'{new[j]:.2f}',19,gold,'rm')
        text(1310,y,f'{new[j]-old[j]:+.2f}',19,'white','rm')
    btn(511,487,190,49,'Ripristina','wind_reset')
    btn(712,487,258,49,'Applica ali','wind_apply')
    btn(983,487,353,49,'Prova in galleria • 1 giorno','wind_day')
    text(516,569,f'Tecnico {engineer(a,2)}/5   •   Esperienza per entrambe le auto   •   Correzione sulla vettura {a.test_car+1}   −{wind_gain(a)}',18,width=804)
    text(516,613,a.wind_note or 'Applica le ali per usare questi angoli nelle prove in pista e nel GP.',19,gold,width=800)
