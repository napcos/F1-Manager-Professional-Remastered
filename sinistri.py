"""Condizione dei pezzi per matricola oppure per sede di primo equipaggiamento."""
import native,production,struct

TYPES=(2,3,14,16,15,11,13,12,6)
NAMES=dict(zip(TYPES,production.PARTS))
NAMES[5]='Modulo interno 5'
NAMES[9]='Motore'

def key(a,car,t):
    uid=a.fitted[car][TYPES.index(t)] if t in TYPES else 0
    return str(uid) if uid else f'{car}/{t}'

def restore(a,settings):
    a.wear=(settings or {}).get('wear',{})
    valid={str(u.id) for u in production.warehouse(a) if u.presente}
    valid.update(f'{car}/{t}' for car in range(3) for t in NAMES)
    a.usage=(settings or {}).get('usage',{})
    if type(a.usage)!=dict or any(k not in valid or type(v)!=int or not 1<=v<=100 for k,v in a.usage.items()):raise ValueError('Usura')
    a.cover=(settings or {}).get('cover',[])
    if a.cover!=[] and (type(a.cover)!=list or len(a.cover)!=2 or any(type(v)!=int for v in a.cover) or not 0<=a.cover[0]<=100 or not 0<=a.cover[1]<=10**12):raise ValueError('Copertura')
    if type(a.wear)!=dict or any(k not in valid or type(v)!=int or not 0<=v<100 for k,v in a.wear.items()):
        raise ValueError('Condizione ricambi')

def crash(a,car,seed):
    keys=[key(a,car,t) for t in a.damage_types]
    values=native.damage(seed,a.damage_types,[condition(a,k) for k in keys])
    for k,v in zip(keys,values):
        if v<condition(a,k):a.wear[k]=v

def faults(a,car):
    return [t for t in NAMES if key(a,car,t) in a.wear]

def quote(a,k,t):
    if k.isdigit():
        value=production.warehouse(a)[int(k)-1].prezzo
    elif t==9:
        engine=struct.unpack_from('<I',a.lap_data,len(a.lap_data)-19*1212+a.team*1212+68)[0]
        value=struct.unpack_from('<I',a.lap_data,64+5100+(engine-1)*3324+52)[0]
    elif t in TYPES:
        idx=TYPES.index(t)
        value=native.part_quote(a.finance.rates[production.SLOTS[idx]],a.finance.workforce[a.team],
                                1,3,0,1)[0]
    else:value=0
    loss=100-condition(a,k)
    return (value//2 if t==9 else value*loss*3//200,1+(loss+9)//10)

def spend_time(a,minutes):
    import weekend
    c=a.cargo
    w=weekend.entry(a,c['gp'])
    stage=weekend.stage(w)
    if stage<5:
        delay=c.get('wait_ms',0)+minutes*60000
        if delay+weekend.elapsed(w,stage)>=weekend.LIMITS[stage]:
            a.box_notice='Tempo insufficiente nella sessione'
            return False
        c['wait_ms']=delay
    c['service_min']=c.get('service_min',0)+minutes
    return True

def repair(a,k,t):
    if condition(a,k)==100:return
    cost,minutes=quote(a,k,t)
    if a.cargo and a.cargo['away'] and not spend_time(a,minutes):return
    if t==9 and a.cover:
        gross=cost
        cost-=credit(a,t,cost)
        a.cover[1]=max(0,a.cover[1]-gross)
    a.cash.repairs.append([a.season.today.isoformat(),cost])
    a.wear.pop(k,None)
    a.usage.pop(k,None)
    a.store()

def credit(a,t,cost):
    return min(cost,a.cover[1])*a.cover[0]//100 if t==9 and a.cover else 0

def condition(a,k):
    return a.wear.get(k,100-a.usage.get(k,0))

def race_end(a,w,result,monitor,gp,cars):
    codes={str(r[0]):monitor[882+r[0]] for r in result if monitor[882+r[0]]}
    w['retired']=codes
    for i,car in enumerate(cars):
        driver=w['rows'][i][1]
        r=next((v for v in result if v[0]==driver),None)
        if not r:continue
        distance=r[2]*a.tracks[gp][1]
        for t in (*TYPES,9):
            k=key(a,car,t)
            life=production.warehouse(a)[int(k)-1].durata if k.isdigit() else 0
            life=life or (600000 if t==9 else 1800000)
            if distance:
                a.usage[k]=min(100,a.usage.get(k,0)+max(1,round(100*distance/life)))
                if a.usage[k]==100:a.wear[k]=0
        if codes.get(str(driver))==3000:crash(a,car,a.seed+gp*101+50+i)
        if codes.get(str(driver))==2000:a.wear[key(a,car,9)]=0

def entries(a):
    rows=[]
    for u in production.warehouse(a):
        if not u.presente or u.id in production.loaded(a):continue
        car=next((i for i,row in enumerate(a.fitted) if u.id in row),None)
        rows.append((str(u.id),TYPES[u.indice],car))
    for car in range(3):
        for t in NAMES:
            k=key(a,car,t)
            if not k.isdigit() and condition(a,k)<100:rows.append((k,t,car))
    return sorted(rows,key=lambda row:condition(a,row[0]))

def service(a,cmd,n):
    if cmd=='service':
        a.service_page=0;a.discard_pending=None;return
    if a.service_page is None:return
    rows=entries(a)
    if cmd=='service_back':
        a.service_page=None;a.discard_pending=None;return
    if cmd=='service_next':
        a.service_page=(a.service_page+n)%max(1,len(rows))
        a.discard_pending=None;return
    if not rows:return
    k,t,car=rows[a.service_page%len(rows)]
    if cmd=='service_repair':
        a.discard_pending=None
        return repair(a,k,t)
    if car is not None or not k.isdigit() or int(k)!=n:return
    if cmd=='discard':a.discard_pending=k
    if cmd=='discard_yes' and a.discard_pending==k:
        a.scrapped.add(n)
        a.wear.pop(k,None);a.usage.pop(k,None)
        a.discard_pending=None
        a.store()

def draw_service(a,panel,txt,btn):
    panel(175,106,625,372)
    rows=entries(a)
    txt(200,132,'OFFICINA',15,'#ffcf65')
    btn(400,334,195,26,'Indietro','service_back')
    if not rows:
        txt(202,202,'Nessun componente da gestire',12);return
    pos=a.service_page%len(rows)
    k,t,car=rows[pos]
    loc='Magazzino' if car is None else 'Vettura '+'12T'[car]
    txt(593,132,f'{pos+1} / {len(rows)}',11,'white','rm')
    txt(202,165,NAMES[t]+('  #'+k if k.isdigit() else '  di serie'),13,width=380)
    txt(202,193,f'{loc}     Condizione {condition(a,k)}%',11,width=385)
    if a.discard_pending==k:
        txt(202,229,'Eliminare definitivamente questa matricola?',11,'#ffcf65',width=393)
        btn(202,270,190,27,'Annulla','service_next',0)
        btn(405,270,190,27,'Conferma scarto','discard_yes',int(k))
        return
    if condition(a,k)<100:
        cost,_=quote(a,k,t)
        reduction=credit(a,t,cost)
        txt(202,223,f'Preventivo {cost:,}     Fornitore {reduction:,}',11,width=390)
        btn(202,260,190,27,f'Ripara   {cost-reduction:,}','service_repair')
    if car is None:btn(405,260,190,27,'Scarta','discard',int(k))
    else:txt(405,274,'Montato sulla vettura',10,width=180)
    btn(202,334,80,26,'‹','service_next',-1)
    btn(294,334,80,26,'›','service_next',1)
