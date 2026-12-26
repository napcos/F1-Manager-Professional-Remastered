"""Interfaccia al motore incorporato oppure alla libreria di sviluppo."""
import ctypes as c
from functools import lru_cache
from pathlib import Path
import os
if os.name=="nt":lib=c.CDLL(str(Path(__file__).with_name("core.dll")))
else:lib=c.CDLL(None)
if not hasattr(lib,'video_version'):
    lib=c.CDLL(str(Path(__file__).with_name('core.so')))
P,I=c.c_void_p,c.c_int
def bind(name,ret,*args):
    f=getattr(lib,name)
    f.argtypes=args
    f.restype=ret
    return f
version=bind('video_version',I)()
advance=bind('next_day',I,I,I,I)
interest=bind('sponsor_interest',I,I,I)
loan=bind('loan',I,I,I,I,c.POINTER(c.c_int64))
create=bind('screen_new',P,P)
close=bind('screen_delete',None,P)
upload=bind('screen_upload',I,P,c.c_char_p,I,I,I)
present=bind('screen_present',I,P)

def schedule(amount,months,rate):
    data=(c.c_int64*180)()
    if not loan(amount,months,rate,data):
        raise ValueError('Parametri prestito fuori intervallo')
    return [tuple(data[i:i+3]) for i in range(0,months*3,3)]

class Input(c.Structure):
    _fields_=[('kind',I),('code',I),('x',c.c_double),('y',c.c_double),('text',c.c_char_p)]

IGNORE,QUIT,KEY,TEXT,MOTION,DOWN,UP,BLUR,REFRESH=range(9)
read=bind('read_input',I,c.POINTER(Input),I)
_hit=bind('hit_box',I,c.POINTER(c.c_double),I,c.c_double,c.c_double,I)
_key=bind('menu_key',c.c_char_p,c.c_char_p,I,I,I,c.POINTER(I))

def hit(rows,x,y,reverse=True):
    coords=(c.c_double*(4*len(rows)))(*(v for row in rows for v in row[:4]))
    i=_hit(coords,len(rows),x,y,reverse)
    return rows[i] if i>=0 else None

def menu_key(page,scan,focus,saved):
    value=I()
    op=_key(page.encode(),scan,focus,bool(saved),c.byref(value))
    if op:return op.decode(),value.value

_parse=bind('parse_people',I,c.c_char_p,I,c.POINTER(I))
_place=bind('place_staff',I,c.POINTER(I),I,I)
renewal=bind('renewal',I,I,I,I,I,I)

def people(data,drivers):
    count,size=(59,10) if drivers else (76,8)
    buf=(I*(count*size))()
    if b'\0' in data or not _parse(data,drivers,buf):
        raise ValueError('Database del personale non valido')
    return [buf[i:i+size] for i in range(0,len(buf),size)]

def place(heads,i,k):
    buf=(I*5)(*(-1 if j is None else j for j in heads))
    if not _place(buf,i,k):raise ValueError('Incarico non valido')
    heads[:]=[None if j==-1 else j for j in buf]

import json
S=c.c_char_p
_load=bind('load_game',I,S,I,c.POINTER(S),P)
_save=bind('save_game',I,S,I,S,P)
def roster_buffer(pairs):
    if pairs is None:return None
    if len(pairs)!=19 or any(len(row)!=2 for row in pairs):raise ValueError('Organico non valido')
    return (I*38)(*(i for row in pairs for i in row))

def load(path,pairs=None):
    data=S()
    err=_load(os.fsencode(path),path.name=='carriera.json',c.byref(data),roster_buffer(pairs))
    if err:raise OSError(err,os.strerror(err),path)
    return json.loads(data.value)

def save(path,state,pairs=None):
    data=json.dumps(state,ensure_ascii=False,allow_nan=False).encode()
    err=_save(os.fsencode(path),path.name=='carriera.json',data,roster_buffer(pairs))
    if err:raise OSError(err,os.strerror(err),path)

M=c.c_int64
MP=c.POINTER(M)
bank_payment=bind("installment354",M,I,I,I)
bank_terms=bind("bank354",None,I,I,I,I,M,M,M,M,MP)
generated_salary=bind('generated_pay',I,I,I,I,I)
draw_salary=bind('draw_salary',I,c.POINTER(c.c_uint32),I,I)
_costs=bind('driver_costs',None,MP,I,I,MP)
_payroll=bind('payroll',M,MP,I)
_forecast=bind('forecast',None,MP,I,MP)
_balance=bind('balance',None,MP,MP,I,M,M,MP)

def costs(data,months,champion):
    out=(M*6)()
    _costs((M*8)(*data),months,champion,out)
    return [tuple(out[:3]),tuple(out[3:])]

def payroll(values):
    pay=list(values)
    return _payroll((M*len(pay))(*pay),len(pay))

def forecast(months,values):
    out=(M*5)()
    _forecast((M*11)(*values),months,out)
    return tuple(out)

def balance(budget,rows,initial,principal):
    payments=[v for row in rows for v in row[:2]]
    out=(M*3)()
    _balance((M*5)(*budget),(M*len(payments))(*payments),len(payments),initial,principal,out)
    return tuple(out)

_close_month=bind('close_month',None,M,I,M,M,M,M,MP)
def close_month(*args):
    out=(M*5)()
    _close_month(*args,out)
    return list(out)

_quote=bind('part_quote',I,c.POINTER(I),c.POINTER(I),I,I,I,I,I,c.POINTER(I))
def part_quote(limits,team,engineer,material,setting,project=1,supplier=1):
    out=(I*3)()
    if not _quote((I*4)(*limits),(I*8)(*team),engineer,material,setting,project,supplier,out):
        raise ValueError('Parametri di produzione non validi')
    return tuple(out)

_inventory=bind('inventario317',I,I,c.POINTER(I),I,c.POINTER(I),I)
def inventory(day,rows):
    if len(rows)>65535 or any(len(row)!=11 or any(type(v)!=int or not -2**31<=v<2**31 for v in row) for row in rows):
        raise ValueError('Ordini fuori intervallo')
    buf=(I*(11*len(rows)))(*(v for row in rows for v in row))
    capacity=sum(row[2] for row in rows)
    if capacity<0 or capacity>65535:raise ValueError("Capacità magazzino")
    out=(I*(capacity*7))()
    count=_inventory(day,buf,len(rows),out,capacity)
    if count<0:raise ValueError('Ordini incompatibili con la data di carriera')
    return [tuple(out[k:k+7]) for k in range(0,count*7,7)]

_summary=bind('contract_summary',I,c.POINTER(M),c.POINTER(M))
def contract_summary(values):
    if len(values)!=12 or any(type(v)!=int or abs(v)>10**15 for v in values):
        raise ValueError('Dati contrattuali non validi')
    out=(M*7)()
    if not _summary((M*12)(*values),out):raise ValueError('Importi fuori intervallo')
    return tuple(out)

_garage=bind('garage320',I,P,I,P,I,I,I,P)
def garage(units,rows,change=None):
    if (type(rows)!=list or len(rows)!=3 or len(units)>65535 or
        any(type(row)!=list or len(row)!=9 for row in rows)):
        raise ValueError('Configurazione vetture non valida')
    ids=[v for row in rows for v in row]
    if any(type(v)!=int or not 0<=v<=len(units) for v in ids):
        raise ValueError('Matricola non valida')
    if change is not None and any(type(v)!=int or not 0<=v<=65535 for v in change):
        return None
    slots=(I*27)(*ids)
    types=(I*len(units))(*(u.indice if u.presente else -1 for u in units))
    out=(I*(9+len(units)))()
    result=_garage(types,len(units),slots,*(change or (-1,0,0)),out)
    if result<0:raise ValueError('Pezzo incompatibile, occupato o non consegnato')
    if result==0:return None
    return [slots[i:i+9] for i in range(0,27,9)],out[:9],out[9:]

season_date=bind('season_date',I,I,I)
settlement_month=bind('settlement_month',I,I)
_move=bind('season_move',I,I,P,I,I,P,I,P)
def season_move(day,races,step=-1,target=0,due=()):
    if len(races)!=17:raise ValueError('Attesi 17 GP')
    out=(I*4)()
    if not _move(day,(I*17)(*races),step,target,(I*len(due))(*due),len(due),out):
        raise ValueError('Calendario 1997 non valido')
    return tuple(out)

_technical=bind('tecnica353',I,S,I,c.c_uint32,I,I,I,P,P,P,I,P,P,P)
def technical(data,seed,months,team,levels,years=0,history=(),current=None,impact=None,work=None):
    if current is None:current=[levels[:12]]*months
    if not 0<=months<=12 or len(current)!=months or len(history)>years:
        raise ValueError('Periodo sviluppo IA')
    for year in history:
        if type(year)!=list or len(year)!=12:raise ValueError('Anno sviluppo IA')
    rows=[row for season in (*history,current) for row in season]
    if any(type(r)!=list or len(r)!=12 or any(type(v)!=int or not 1<=v<=9 for v in r) for r in rows):
        raise ValueError('Livelli sviluppo IA')
    monthly=(I*max(1,12*len(rows)))(*(v for r in rows for v in r))
    effects=(I*19)()
    ledger=(I*(19*9))()
    rules=(I*56)()
    rivals=(c.c_float*76)()
    if len(levels)<19 or _technical(data,len(data),seed,months,team,years,(I*19)(*levels[:19]),rules,rivals,len(history),monthly,effects,ledger):
        raise ValueError('Tabelle tecniche incompatibili')
    if work is not None:work[:]=[ledger[j:j+9] for j in range(0,len(ledger),9)]
    if impact is not None:impact[:]=effects[:]
    def limits(k):
        return rules[k]/1000,[rules[j:j+3] for j in range(k+1,k+28,3)]
    return limits(0),limits(28),[rivals[j:j+4] for j in range(0,76,4)]

_laps=bind('prova351',I,S,I,I,I,I,P,P,P)
def profile(row):
    # grammi, millesimi di carico e millesimi di resistenza
    return [round(1000*v) for v in row[:3]]

def packed_car(bonus,series):
    if len(bonus)!=9 or len(series)!=3:raise ValueError('Configurazione vettura')
    return (I*12)(*bonus,*series)

def laps(data,team,driver,gp,setup,bonus,series=(0,0,0)):
    out=(c.c_double*6)()
    if _laps(data,len(data),team,driver,gp,(I*6)(*setup),packed_car(bonus,series),out):
        raise ValueError('Prova in pista non riuscita')
    return tuple(out)


_climate=bind('clima368',I,S,I,I,c.c_uint32,P)
@lru_cache(maxsize=64)
def climate(data,gp,seed):
    samples=(I*560)()
    if not _climate(data,len(data),gp,seed,samples):raise ValueError('Clima circuito')
    return tuple(samples)

_weekend=bind('weekend375',I,S,I,I,I,c.c_uint32,P,P,P,P,P,P,P,I,P,P,P,P)
def weekend(data,gp,phase,seed,rows,racks=None,stint=None,fuel=None,monitor=None,weather=None,gears=None,mix=None,brakes=None,changes=None):
    if len(rows)!=24 or any(len(row) not in (19,22) for row in rows):raise ValueError('Iscritti non validi')
    buf=(I*(24*22))(*(v for row in rows for v in (row if len(row)==22 else [*row,0,0,0])))
    out=(I*(24*7))()
    if racks is not None and (len(racks)!=2 or any(len(r)!=26 for r in racks)):raise ValueError('Treni')
    raw=(I*52)(*(v for r in racks for v in r)) if racks is not None else None
    if stint is None:stint=[12,12] if phase==1 else [3,3]
    tank=(I*10)(*(fuel if fuel is not None else stint))
    console=(I*941)(*(monitor or []))
    series,base=weather or (None,0)
    if series is not None and (len(series)!=560 or not 0<=base<=28800000):raise ValueError('Meteo')
    climate_data=(I*560)(*series) if series is not None else None
    if gears is not None and (len(gears)!=2 or any(len(g)!=5 for g in gears)):raise ValueError('Cambio')
    ratios=(I*10)(*(v for g in gears for v in g)) if gears is not None else None
    if mix is not None and (len(mix)!=2 or any(type(v)!=int or not 0<=v<=64 for v in mix)):raise ValueError('Miscela')
    mixture=(I*2)(*mix) if mix is not None else None
    if brakes is not None and (len(brakes)!=2 or any(type(v)!=int or not 0<=v<=94 for v in brakes)):raise ValueError('Freni')
    balance=(I*2)(*brakes) if brakes is not None else None
    events=None
    if changes is not None:
        if len(changes)!=2 or any(len(seq)>128 for seq in changes):raise ValueError('Ordini freni')
        flat=[len(seq) for seq in changes]
        for seq in changes:
            previous=0
            for ms,value in seq:
                if (type(ms)!=int or not previous<ms<=28800000 or
                        type(value)!=int or not 0<=value<=94):raise ValueError('Ordine freni')
                flat.extend((ms,value))
                previous=ms
        events=(I*len(flat))(*flat)
    count=_weekend(data,len(data),gp,phase,seed,buf,out,raw,(I*2)(*stint),tank,console,climate_data,base,ratios,mixture,balance,events)
    if monitor is not None:monitor[:]=console[:]
    if fuel is not None:fuel[:]=tank[:]
    if not 1<=count<=24:raise ValueError('Sessione non completata')
    if raw is not None:racks[:]=[raw[:26],raw[26:]]
    width=7 if phase==2 else 3
    return [out[i:i+width] for i in range(0,width*count,width)]

engine_life=bind('durata_miscela372',I,I,I)

_damage=bind('danni332',I,c.c_uint32,P,P)
def damage(seed,types,values):
    if len(types)!=8 or len(values)!=8:raise ValueError('Tipi incidente')
    buf=(I*8)(*values)
    if _damage(seed,(I*8)(*types),buf)<0:raise ValueError('Danni')
    return buf[:]

reputation=bind('reputazione334',c.c_float,c.c_float,I,I,I,c.c_uint)
_ads=bind('pubblicita334',I,P,P,I,I,I,I,P)
def advertising(table,slots,level,target,mood,years):
    out=(I*2)()
    mask=(I*56)(*(int(j in slots) for j in range(56)))
    grade=_ads((I*86)(*table),mask,level,target,mood,years,out)
    if not grade:raise ValueError('Dati pubblicità')
    return grade,*out

_market336=bind('mercato336',I,c.c_uint,I,P,P,P,P,P)
def rival_market(seed,team,roster,levels,drivers,reserved):
    skills=(I*236)(*(v for p in drivers for v in (p.talent,p.experience,p.focus,p.form)))
    mask=(I*59)(*(int(i in reserved) for i in range(59)))
    out=(I*38)()
    if not _market336(seed,team,roster_buffer(roster),(I*19)(*levels),skills,mask,out):
        raise ValueError('Mercato rivali incompleto')
    return [out[2*j:2*j+2] for j in range(19)]

_pilot337=bind('pilota337',I,c.c_uint,I,I,I,P)
def life(seed,age=0,focus=0,mode=0):
    out=(I*16)()
    v=_pilot337(seed,age,focus,mode,out)
    return list(out) if mode==2 else v

_performance=bind('prestazione338',I,c.c_uint,I,I,I,I,P)
def performance(seed,points,retired,level,managed,driver):
    stats=(I*3)(driver.experience,driver.motivation,driver.form)
    if not _performance(seed,points,retired,level,managed,stats):
        raise ValueError('Risultato non valido')
    return list(stats)

engineer_level=bind('tecnico339',I,c.c_uint,I,I,I)
pit_delay=bind('ritardo339',I,I,I)

_staff340=bind('tecnici340',I,c.c_uint,I,P,P)
def staff_market(seed,managed,rows):
    data=(I*(76*7))(*(v for row in rows for v in row))
    out=(I*(76*4))()
    if len(rows)!=76 or not _staff340(seed,managed,data,out):
        raise ValueError('Mercato ingegneri')
    return [out[i:i+4] for i in range(0,len(out),4)]

interested_mechanics=bind('interessati341',I,I,I,I,I,I,I)
mechanic_average=bind('media341',I,I,I,I,I)

_departments=bind('reparti342',I,c.c_uint,P,P,P,P)
def departments(values,seed=0,results=None,levels=None,heads=None):
    if not isinstance(values,list) or len(values)!=15 or any(type(v)!=int or not 0<=v<=100 for v in values):
        raise ValueError('Dati reparti')
    data=(I*15)(*values)
    if results is not None:
        if (len(results),len(levels),len(heads))!=(4,13,10):raise ValueError('Parametri reparti')
        results,levels,heads=(I*4)(*results),(I*13)(*levels),(I*10)(*heads)
    if not _departments(seed,results,levels,heads,data):raise ValueError('Valori reparti')
    return data[:]

_talk=bind('trattativa343',I,P,P,I,c.c_uint)
def negotiation(values,profile,action,seed):
    if len(values)!=13 or len(profile)!=6:raise ValueError('Dati trattativa')
    buf=(c.c_longlong*13)(*values)
    if not _talk(buf,(I*6)(*profile),action,seed):return values
    return buf[:]
wait_engineer=bind('attesa343',I,I,I,I)

_driver_talk=bind('pilota344',I,P,P,I)
_driver_sign=bind('firma344',I,P,I,I,I)
_driver_roster=bind('organico344',I,I,P,I,P)
def driver_talk(values,profile,action):
    if len(values)!=13 or len(profile)!=15:raise ValueError('Offerta pilota')
    buf=(M*13)(*values)
    if not _driver_talk(buf,(I*15)(*profile),action):return values
    return buf[:]

def driver_sign(values,occupied,locked,year):
    return _driver_sign((M*13)(*values),occupied,int(locked),year)

def driver_roster(year,rows):
    if not isinstance(rows,list) or len(rows)>8 or any(type(r)!=list or len(r)!=7 or
        any(type(v)!=int or not 0<=v<=10**9 for v in r) for r in rows):
        raise ValueError('Organico piloti')
    out=(M*4)()
    if not _driver_roster(year,(M*(7*len(rows)))(*(v for r in rows for v in r)),len(rows),out):
        raise ValueError('Contratti piloti incompatibili')
    return out[:]

_track_test=bind('collaudo345',I,I,I,P)
_develop=bind('sviluppo346',I,I,I,I,I,P)
def track_test(driver,intelligence,rows):
    if len(rows)!=9:raise ValueError('Posizioni di montaggio')
    buf=(I*27)(*(n for row in rows for n in row))
    count=_track_test(driver,intelligence,buf)
    if count<0:raise ValueError('Collaudo non valido')
    return count,[buf[i+1:i+3] for i in range(0,27,3)]

def develop(points,used,grade,level=5):
    out=(I*2)()
    if _develop(points,used,grade,level,out):return out[:]

design_cost=bind('costo346',I,I)
_tunnel=bind('galleria351',I,S,I,P,I,I,P)
_wind_research=bind('ricerca346',I,S,I,I,P,P)
def tunnel(data,bonus,front,rear,series=(0,0,0)):
    out=(c.c_double*5)()
    if len(bonus)!=9 or not _tunnel(data,len(data),packed_car(bonus,series),front,rear,out):
        raise ValueError('Assetto in galleria non valido')
    return out[:]

def wind_research(data,level,ids,points):
    if len(ids)!=18 or len(points)>18 or any(not 0<=i<=len(points) for i in ids):
        raise ValueError('Progetti in galleria non validi')
    buf=(I*18)(*points)
    gain=_wind_research(data,len(data),level,(I*18)(*ids),buf)
    if gain<0:raise ValueError('Dati della galleria non validi')
    return gain,buf[:len(points)]

_site=bind('stabilimento347',I,S,I,I,S,I,c.c_uint32,P,I,P,P,P)
def facilities(data,team,tables,seed,jobs):
    if len(jobs)>24:raise ValueError('Troppi cantieri')
    plots,active,quotes=(I*48)(),(I*10)(),(I*240)()
    rows=(I*(3*len(jobs)))(*(v for row in jobs for v in row))
    if not _site(data,len(data),team,tables,len(tables),seed,rows,len(jobs),plots,active,quotes):
        raise ValueError('Lotti o date di costruzione incoerenti')
    return list(zip(plots[::2],plots[1::2])),active[:5],active[5:],[list(zip(quotes[i:i+10:2],quotes[i+1:i+10:2])) for i in range(0,240,10)]

_staff_range=bind('organico347',I,I,I,P)
def staff_range(kind,count):
    out=(I*2)()
    if not _staff_range(kind,count,out):raise ValueError('Reparto non valido')
    return out[:]

_overhead=bind('gestione348',I,P,I)
_department=bind('reparto350',I,S,I,I,I,I,P,I,I,I,P)
def overhead(counts,investments):
    if len(counts)!=5:raise ValueError('Strutture')
    cost=_overhead((I*5)(*counts),investments)
    if cost<0:raise ValueError('Costi di gestione')
    return cost

def department_work(tables,slot,level,sites,crew):
    return design_quote(tables,slot,level,sites,crew,0,0)[0]

def design_quote(tables,slot,level,sites,crew,x,y,single=False):
    if len(crew)!=5:raise ValueError('Organico')
    cost=I()
    v=_department(tables,len(tables),slot,level,sites,(I*5)(*crew),x,y,int(single),c.byref(cost))
    if v<0:raise ValueError('Parametri reparto')
    return v,cost.value

drag_reduction=bind('resistenza348',I,I,I,I)

_evolve=bind('evolve350',I,I,P,I,I,I,I,I,P)
_profile=bind('profile_code350',I,P,I,I)
part_mass=bind('mass350',I,I,I)
wind_limit=bind('wind_limit350',I,I,I,I)

def evolve(index,axes,level,points,used,priority,quota):
    out=(I*8)()
    if len(axes)!=4:raise ValueError('Assi progetto')
    if _evolve(index,(I*4)(*axes),level,points,used,priority,quota,out):
        return out[:4],*out[4:]

def profile_code(axes,q,drag):
    if len(axes)!=4:raise ValueError('Assi progetto')
    code=_profile((I*4)(*axes),q,drag)
    if not code:raise ValueError('Profilo progetto')
    return code

_rival_pay=bind('ingaggi353',I,c.c_uint,I,P,MP,MP)
def rival_contracts(seed,team,grid,drivers):
    out=(M*38)()
    if len(drivers)!=59 or not _rival_pay(seed,team,roster_buffer(grid),
            (M*59)(*(p.annual for p in drivers)),out):
        raise ValueError('Contratti piloti rivali')
    return {str(i):[out[2*t+j],drivers[i].point,drivers[i].world]
            for t,pair in enumerate(grid) if t!=team for j,i in enumerate(pair)}

supplier_credit=bind('supplier356',M,M,I,M)
fuel_quote=bind('fuel356',I,c.c_uint,I,I,I)

_factory357=bind('factory357',I,I,I,I,I,M,M,MP)
def factory_cost(price,quantity,quality,percent,remaining,balance):
    out=(M*6)()
    if not _factory357(price,quantity,quality,percent,remaining,balance,out):
        raise ValueError('Costo ordine di produzione')
    return tuple(out)

promise_interest=bind('promise358',I,I,I,I,I)
promise_result=bind('promise_result358',I,I,I,I,I)

_private_run=bind('collaudo359',I,I,I,I,P)

def private_run(metres,price,usage):
    out=(I*3)()
    if _private_run(metres,price,usage,out):raise ValueError('Dati collaudo')
    return tuple(out)
