"""Trasferta 1997. Le matricole restano legate al lotto di origine."""
from PIL import Image,ImageDraw,ImageOps
from hd import face
from classic import italic
import forniture,production,weekend,struct,time,prove,sinistri

SCREENS=('garage_gp','setup_gp','rampa','carico','gomme','vetture','viaggio','ufficio_gp','box_gp','tattica_gp','monitor_gp')
AIR=(0,1,2,6,15)
# Centri delle aree sulla vista dall'alto della vettura nel PCX 90.
AREAS=((405,366),(205,320),(374,352),(307,360),(273,325),(336,344),(342,378),(241,362),(256,343))
def capacity(a):
    return a.volumes[0]*a.facilities[4]

def volume(a):
    c=a.cargo
    units=production.warehouse(a)
    return 300*sum(c['cars'])+a.volumes[1]*sum(map(sum,c['tyres']))+sum(a.volumes[2+units[k-1].indice] for k in c['parts'])

def ready(a):
    c=a.cargo
    if sum(c['cars'])<2:return 'Carica almeno due vetture'
    if any(sum(row[:4])!=9 or not row[4] for row in c['tyres']):return 'Gomme incomplete'
    if volume(a)>capacity(a):return 'Trasporto completo'
    if a.season.today!=a.season.dates[c['gp']]:return 'In attesa della partenza'
    return ''

GEARS=(15,28,40,52,60)

def brakes(c,car):
    return c.get('brakes',{}).get(str(car),47)

def mixture(c,car):
    return c.get('mix',{}).get(str(car),30)

def gears(c,car):
    return list(c.get('gears',{}).get(str(car),GEARS))

def move_gear(g,n):
    k,pos=divmod(n,65)
    g[k]=max(g[k-1]+1 if k else 1,min(pos+1,g[k+1]-1 if k<4 else 65))
    return g

def restore(a,c):
    a.cargo=None
    if c is None:return
    if type(c)!=dict or type(c.get('gp'))!=int or c['gp']!=a.season.upcoming() or type(c.get('away'))!=bool:
        raise ValueError('Trasferta non valida')
    cars,tyres,parts=c.get('cars'),c.get('tyres'),c.get('parts')
    if type(cars)!=list or len(cars)!=3 or any(type(v)!=bool for v in cars):raise ValueError('Vetture')
    if 'seats' in c:
        pair=c['seats']
        if type(pair)!=list or len(pair)!=2 or any(type(i)!=int or i not in range(3) or not cars[i] for i in pair) or pair[0]==pair[1]:raise ValueError('Assegnazione vetture')
    if type(c.get('service_min',0))!=int or c.get('service_min',0)<0:raise ValueError('Tempi box')
    if type(tyres)!=list or len(tyres)!=2:raise ValueError('Gomme')
    for row in tyres:
        if type(row)!=list or len(row)!=5 or any(type(v)!=int or not 0<=v<=10000 for v in row) or sum(row[:4])>9 or sum(bool(v) for v in row[:4])>2:
            raise ValueError('Treni non validi')
    free={u.id for u in production.warehouse(a) if u.presente}
    for r in a.fitted:free.difference_update(r)
    if type(parts)!=list or any(type(k)!=int or k not in free for k in parts) or len(set(parts))!=len(parts):raise ValueError('Ricambi')
    import treni
    if type(c.get('skip',[]))!=list or any(type(v)!=int or v not in (0,1,2,4) for v in c.get('skip',[])):raise ValueError('Sessioni')
    for key in ('practice','requested','loaded'):
        values=c.get(key,[3,3])
        if type(values)!=list or len(values)!=2 or any(type(v)!=int or not 1<=v<=32 or (key=='practice' and v<3) for v in values):raise ValueError('Piano box')
    if type(c.get('wait_ms',0))!=int or not 0<=c.get('wait_ms',0)<max(weekend.LIMITS):raise ValueError('Attesa')
    style=c.get('style',[0,0])
    if type(style)!=list or len(style)!=2 or any(type(v)!=int or v not in range(-100,101,20) for v in style):raise ValueError('Stile')
    if 'wall' in c:
        orders=c['wall']
        if (not c['away'] or 'live' in c or weekend.stage(weekend.entry(a,c['gp']))!=5
                or type(orders)!=list or not 1<=len(orders)<=1+a.tracks[c['gp']][0]
                or any(type(row)!=list or len(row)!=2 or any(type(v)!=int or v not in range(-100,101,20)
                       for v in row) for row in orders)):raise ValueError('Muretto')
    if 'solo' in c and ('live' not in c or type(c['solo'])!=int or c['solo'] not in (0,1)):raise ValueError('Pilota in pista')
    if 'stagger' in c:
        v=c['stagger']
        w=weekend.entry(a,c['gp'])
        step=weekend.stage(w)
        if ('live' not in c or 'solo' in c or not c['away'] or step>=5 or
                type(v)!=list or len(v)!=3 or any(type(x)!=int for x in v) or
                v[0] not in (0,1) or not 0<v[1]<=v[2] or
                weekend.elapsed(w,step)+c.get('wait_ms',0)+v[1]>=weekend.LIMITS[step]):
            raise ValueError('Uscita sfalsata')
    if any(k in c for k in ('prior_ms','pit_runs','parked')):
        runs=c.get('pit_runs')
        prior=c.get('prior_ms')
        if ('stagger' not in c or 'sets' not in c or type(runs)!=list or not runs or
                type(prior)!=int or not 0<=prior<=c['stagger'][1] or
                ('parked' in c and (type(c['parked'])!=int or c['parked']!=c['stagger'][0]))):
            raise ValueError('Sosta in corso')
        for run in runs:
            if type(run)!=list or len(run)!=6:raise ValueError('Uscita box')
            i,best,tank,num,before,after=run
            if (type(i)!=int or i not in (0,1) or type(best)!=int or not 0<=best<4000000 or
                    type(num)!=int or not 1<=num<=10 or type(tank)!=list or len(tank)!=10 or
                    any(type(x)!=int or not 0<=x<=100000000 for x in tank) or
                    any(tank[1-i::2]) or not 2<=tank[8+i]<=32 or
                    any(type(row)!=list or len(row)!=10 or any(type(x)!=int or not 0<=x<=100 for x in row) for row in (before,after))):
                raise ValueError('Rapporto uscita')
        if step==3:
            for i,total in enumerate(weekend.plan(w)):
                if total+sum(r[2][8+i] for r in runs)>weekend.remaining(w)[i]:raise ValueError('Limite giri')
    state=c.get('live',[1,0,0])
    if type(state)!=list or len(state)!=3 or any(type(v)!=int or not 0<=v<=32 for v in state) or not state[0] or 1 in state[1:]:raise ValueError('Monitor')
    if 'brake_log' in c:
        log=c['brake_log']
        if 'live' not in c or type(log)!=list or len(log)!=2:raise ValueError('Registro freni')
        for seq in log:
            if type(seq)!=list or len(seq)>129:raise ValueError('Ordini freni')
            previous=-1
            for event in seq:
                if (type(event)!=list or len(event)!=2 or any(type(v)!=int for v in event)
                        or not previous<event[0]<=28800000 or not 0<=event[1]<=94
                        or (previous<0 and event[0]!=0)):raise ValueError('Ordine freni')
                previous=event[0]
    for key in ('brakes','saved_brakes'):
        table=c.get(key,{})
        if (type(table)!=dict or set(table)-{'0','1','2'} or
                any(type(v)!=int or not 0<=v<=94 for v in table.values())):raise ValueError('Freni')
    for key in ('mix','saved_mix'):
        table=c.get(key,{})
        if (type(table)!=dict or set(table)-{'0','1','2'} or
                any(type(v)!=int or not 0<=v<=65 for v in table.values())):raise ValueError('Miscela')
        # La 0.3.71 consentiva anche il valore 65.
        for car in table:table[car]=min(64,table[car])
    for key in ('gears','saved_gears'):
        table=c.get(key,{})
        if type(table)!=dict or set(table)-{'0','1','2'}:raise ValueError('Cambio')
        for g in table.values():
            if (type(g)!=list or len(g)!=5 or any(type(v)!=int or not 1<=v<=65 for v in g)
                    or g!=sorted(set(g))):raise ValueError('Rapporti')
    saved=c.get('saved_setup',{})
    if type(saved)!=dict or set(saved)-{'0','1','2'}:raise ValueError('Memoria assetto')
    for row in [c.get('reserve_setup',list(prove.BASE[:3])),*saved.values()]:
        if (type(row)!=list or len(row)!=3 or any(type(v)!=int or not lo<=v<=hi
                for v,(lo,hi,_) in zip(row,prove.LIMITS))):raise ValueError('Assetto box')
    treni.validate(c)
    a.cargo=c
    if volume(a)>capacity(a) or (c['away'] and ready(a)):raise ValueError('Carico non valido')

def move(a,uid):
    c=a.cargo
    if uid in c['parts']:c['parts'].remove(uid);return
    units=production.warehouse(a)
    if not 1<=uid<=len(units):return
    unit=units[uid-1]
    if unit.presente and not any(uid in r for r in a.fitted) and volume(a)+a.volumes[2+unit.indice]<=capacity(a):
        c['parts'].append(uid)

def automatic(a):
    c=a.cargo
    c['cars']=[True]*3
    c['parts']=[]
    for j in range(2):
        tyre=a.setups.get(str(2*c['gp']+j),[30,30,9,2])[3]
        slick=tyre-1 if tyre!=5 else 1
        row=[0,0,0,0,1]
        row[slick]=6;row[2 if slick!=2 else 1]=3
        c['tyres'][j]=row
    units=sorted(production.warehouse(a),key=lambda u:-u.qualita)
    for u in units:move(a,u.id)

def enter(a):
    gp=a.season.upcoming()
    if gp is None:a.screen='calendar';return
    a.track=gp
    if weekend.entry(a,gp):
        weekend.open_gp(a,gp);return
    if not a.cargo or a.cargo['gp']!=gp:
        a.cargo=dict(gp=gp,away=False,cars=[False]*3,tyres=[[0]*5 for _ in range(2)],parts=[],auto=False)
    if a.cargo['away']:a.screen='ufficio_gp';return
    a.screen='rampa';a.load_part=0;a.stars=1;a.offsets=[0,0];a.inspect=(0,0)
    if a.season.today==a.season.dates[gp] and not a.cargo['auto'] and a.engineers.heads[4] is not None:
        automatic(a);a.cargo['auto']=True;a.store()

def seats(a):
    cars=a.cargo['cars']
    return a.cargo.get('seats',[i if cars[i] else 2 for i in range(2)])

def settings(a,car):
    pair=seats(a)
    if car not in pair:return a.cargo.setdefault('reserve_setup',list(prove.BASE[:3]))
    return a.setups.setdefault(str(2*a.cargo['gp']+pair.index(car)),list(prove.BASE))

def items(a,side):
    return [u for u in production.warehouse(a) if u.presente and u.indice==a.load_part and
            (u.id in a.cargo['parts'])==bool(side) and not any(u.id in r for r in a.fitted)]

def change_fuel(c,w,step,cmd,n):
    totals=weekend.program(w,c,step)
    loaded=c.setdefault('loaded',[v or 3 for v in totals])
    requested=c.setdefault('requested',loaded[:])
    if cmd=='fuel':
        i,j=divmod(n,2)
        requested[i]=max(1,min(32,requested[i]+2*j-1))
    else:loaded[n]=requested[n]

def action(a,cmd,n):
    c=a.cargo
    a.box_notice=''
    if a.screen=='monitor_gp':
        if 'wall' in c:
            if cmd in ('wall_next','wall_finish','wall_style'):return weekend.pitwall(a,cmd,n)
            return
        return weekend.advance(a,cmd,n)
    if cmd=='wall' and a.screen=='ufficio_gp':return weekend.pitwall(a,cmd)
    if cmd=='reload':
        if a.engineers.heads[4] is not None and a.season.today==a.season.dates[c['gp']] and not c['auto']:
            automatic(a);c['auto']=True;a.store()
        a.screen='carico';return
    if cmd=='cycle':a.load_part+=n;return
    if cmd=='arrive':a.screen='ufficio_gp';return
    if a.screen in ('ufficio_gp','tattica_gp','garage_gp'):
        a.gp_index=c['gp']
        w=weekend.entry(a,c['gp'])
        step=weekend.stage(w)
        if cmd=='wait_track' and step<5 and a.screen=='tattica_gp':
            delay=c.get('wait_ms',0)+60000
            if weekend.elapsed(w,step)+delay<weekend.LIMITS[step]:
                c['wait_ms']=delay
                a.store()
            return
        if cmd=='start_driver' and a.screen=='tattica_gp':return weekend.live(a,driver=n)
        if cmd=='live':return weekend.live(a)
        if cmd=='style':
            i,j=divmod(n,2)
            v=c.setdefault('style',[0,0])
            v[i]=max(-100,min(100,v[i]+20*(2*j-1)))
            a.store();return
        if cmd=='scroll_gp':a.gp_scroll=(getattr(a,'gp_scroll',0)+n)%24;return
        if cmd=='tactic' and step<5:
            a.screen='tattica_gp';return
        if cmd=='tactic' and step==5:weekend.open_gp(a,c['gp']);a.gp_view=3;return
        if cmd=='gp_run':
            a.gp_scroll=0
            return weekend.action(a,cmd,n)
        if cmd=='skip' and n in (0,1,2,4) and n>=step:
            marked=c.setdefault('skip',[])
            if n in marked:marked.remove(n)
            else:marked.append(n)
            a.store();return
        if cmd in ('fuel','refuel') and step<5:
            change_fuel(c,w,step,cmd,n)
            a.store();return
        if cmd=='laps' and step in (0,1,2,4):
            i,j=divmod(n,2)
            v=c.setdefault('practice',[3,3])
            limit=weekend.lap_limits(w,c,step)[i]
            if limit<3:return
            v[i]=max(3,min(limit,min(v[i],limit)+2*j-1))
            a.store();return
        if cmd=='laps' and step==3:
            i,j=divmod(n,2)
            v=weekend.plan(w)
            choices=[0]+list(range(3,weekend.remaining(w)[i]+1))
            v[i]=choices[max(0,min(len(choices)-1,choices.index(v[i])+2*j-1))]
            w['plan']=v;a.store();return
    if a.screen=='setup_gp' and 'parked' in c:
        i=c['parked']
        if cmd in ('setup','copy_setup'):return
        if cmd=='pit_laps' and n in (0,1):
            w=weekend.entry(a,c['gp'])
            if weekend.stage(w)==3:
                v=w['plan']
            else:v=c.setdefault('practice',[3,3])
            limit=weekend.pit_limit(a,i)
            v[i]=max(3,min(limit,min(v[i],limit)+2*n-1))
            a.store();return
        if cmd=='next_lap' or (cmd=='start_driver' and n==i):return weekend.advance(a,cmd,n)
    if cmd=='route_gp' and a.screen=='setup_gp':
        a.route_gp=not getattr(a,'route_gp',False);return
    if cmd=='setup' and a.screen in ('garage_gp','setup_gp','tattica_gp') and n in range(3) and c['cars'][n]:
        if a.screen!='setup_gp':a.setup_origin=a.screen
        a.route_gp=False;a.boxcar=n;a.screen='setup_gp';return
    if a.screen=='setup_gp':
        car=a.boxcar
        row=settings(a,car)
        key=str(car)
        if cmd=='brakes' and n in range(95):
            c.setdefault('brakes',{})[key]=n
        elif cmd=='mix' and n in range(65):
            c.setdefault('mix',{})[key]=n
        elif cmd=='gear' and n in range(325):
            c.setdefault('gears',{})[key]=move_gear(gears(c,car),n)
        elif cmd=='save_setup':
            c.setdefault('saved_setup',{})[key]=row[:3]
            c.setdefault('saved_gears',{})[key]=gears(c,car)
            c.setdefault('saved_mix',{})[key]=mixture(c,car)
            c.setdefault('saved_brakes',{})[key]=brakes(c,car)
        elif cmd=='load_setup' and key in c.get('saved_setup',{}):
            row[:3]=c['saved_setup'][key]
            c.setdefault('gears',{})[key]=list(c.get('saved_gears',{}).get(key,GEARS))
            c.setdefault('mix',{})[key]=c.get('saved_mix',{}).get(key,30)
            c.setdefault('brakes',{})[key]=c.get('saved_brakes',{}).get(key,47)
        elif cmd=='default_setup':
            row[:3]=prove.BASE[:3]
            c.get('gears',{}).pop(key,None)
            c.get('mix',{}).pop(key,None)
            c.get('brakes',{}).pop(key,None)
        elif cmd=='copy_setup' and n in range(3) and c['cars'][n]:
            settings(a,n)[:3]=row[:3]
            c.setdefault('gears',{})[str(n)]=gears(c,car)
            c.setdefault('mix',{})[str(n)]=mixture(c,car)
            c.setdefault('brakes',{})[str(n)]=brakes(c,car)
        elif cmd=='adjust' and n in range(6):
            k,j=divmod(n,2)
            lo,hi,delta=prove.LIMITS[k]
            row[k]=max(lo,min(hi,row[k]+delta*(2*j-1)))
        elif cmd in ('fuel','refuel') and car in seats(a):
            w=weekend.entry(a,c['gp'])
            step=weekend.stage(w)
            if step>=5 or (n//2 if cmd=='fuel' else n)!=seats(a).index(car):return
            change_fuel(c,w,step,cmd,n)
        else:row=None
        if row is not None:a.store();return
    if cmd=='gp_sessions':weekend.open_gp(a,c['gp']);return
    if cmd=='boxes':
        a.screen='garage_gp';a.boxcar=seats(a)[0];return
    if cmd=='service_gp':
        a.screen='box_gp';a.load_part=0;a.offsets=[0,0];a.boxcar=seats(a)[0];return
    if cmd=='boxcar' and n in range(3) and c['cars'][n]:a.boxcar=n;return
    if a.screen=='box_gp':
        car=a.boxcar
        pair=seats(a)
        if cmd=='assign' and n in (0,1) and car not in pair and c['cars'][car] and not sinistri.faults(a,car):
            old=settings(a,pair[n])
            spare=settings(a,car)
            old[:3],spare[:3]=spare[:3],old[:3]
            pair[n]=car;c['seats']=pair;a.store();return
        if cmd=='repair' and n in sinistri.faults(a,car):
            return sinistri.repair(a,sinistri.key(a,car,n),n)
        if cmd=='restore_spare' and n in c['parts']:
            return sinistri.repair(a,str(n),sinistri.TYPES[production.warehouse(a)[n-1].indice])
    if cmd=='swap':
        if a.screen!='box_gp' or n not in c['parts'] or str(n) in a.wear or not c['cars'][a.boxcar]:return
        idx=production.warehouse(a)[n-1].indice
        if not sinistri.spend_time(a,2):return
        old=a.fitted[a.boxcar][idx]
        c['parts'].remove(n)
        if old:c['parts'].append(old)
        a.fitted[a.boxcar][idx]=n
    elif cmd=='return_gp':a.screen='ufficio_gp';return
    elif cmd=='return':
        if a.screen=='ufficio_gp':a.room=0
        a.screen={'setup_gp':getattr(a,'setup_origin','garage_gp'),'garage_gp':'ufficio_gp','carico':'rampa','gomme':'carico','vetture':'carico','box_gp':'ufficio_gp','tattica_gp':'ufficio_gp'}.get(a.screen,'office')
        return
    elif cmd=='calendar':a.screen='calendar';return
    elif cmd=='advance_load':
        if a.season.today<a.season.dates[c['gp']]:
            a.mail.advance(a,0,direct=True)
            if a.screen!='mail':
                enter(a)
                if a.screen=='rampa':a.screen='carico'
        return
    elif cmd=='load_page':a.screen=('carico','gomme','vetture')[n];return
    elif cmd=='load_part':a.screen='carico';a.load_part=n;a.offsets=[0,0];return
    elif cmd=='inspect':a.inspect=divmod(n,9);return
    elif cmd=='stars':a.stars=n;return
    elif cmd=='scroll':
        j=n//2
        a.offsets[j]=max(0,min(max(0,len(items(a,j))-2),a.offsets[j]+(1 if n%2 else -1)));return
    elif cmd=='move':move(a,n)
    elif cmd=='bulk':
        for u in items(a,n):
            if (u.qualita<=a.stars if n else u.qualita>=a.stars):move(a,u.id)
    elif cmd=='car':
        if c['cars'][n] or volume(a)+300<=capacity(a):c['cars'][n]=not c['cars'][n]
    elif cmd=='tyre':
        j,k=divmod(n//2,5);row=c['tyres'][j]
        if n%2:
            if volume(a)+a.volumes[1]>capacity(a):return
            if k<4 and (sum(row[:4])>=9 or (not row[k] and sum(bool(x) for x in row[:4])>=2)):return
            row[k]+=1
        elif row[k]:row[k]-=1
    elif cmd=='depart' and not ready(a) and not c['away']:
        forniture.depart(a)
        c['away']=True;a.screen='viaggio';a.arrival=time.monotonic()+2.5
    else:return
    a.store()

def draw(a,W,H):
    c=a.cargo;gp=c['gp'];page=a.screen
    pic={'garage_gp':67,'setup_gp':80,'rampa':22,'carico':90,'vetture':91,'gomme':92,'viaggio':52 if gp in AIR else 51,'ufficio_gp':49,'tattica_gp':102,'monitor_gp':49,'box_gp':91}[page]
    src=a.skin.team_scene(a.base_laps,a.team,pic,c['cars'])
    u=min(W/640,H/480)
    def xy(x,y):return round(W/2+(x-320)*u),round(H/2+(y-240)*u)
    def box(x,y,w,h):return (*xy(x,y),*xy(x+w,y+h))
    l,t,r,b=box(0,0,640,480)
    out=Image.new('RGB',(W,H),'#18191a')
    # Mantieni le proporzioni e prolunga ai lati solo i margini dello sfondo.
    if l>0 and page in ('garage_gp','setup_gp','rampa','viaggio','ufficio_gp','tattica_gp','monitor_gp'):
        from PIL import ImageFilter
        margin=ImageOps.fit(src,(W,H)).filter(ImageFilter.GaussianBlur(max(6,round(10*u))))
        out=Image.blend(out,margin,0.43)
    elif l>0:
        for x,start in [(0,0),(r,615)]:
            out.paste(src.crop((start,0,start+25,480)).resize((l+1,b-t)),(x,t))
    out.paste(src.resize((r-l,b-t),Image.Resampling.LANCZOS),(l,t))
    d=ImageDraw.Draw(out)
    gold='#ffcb56';dark='#17191a';green='#126718'
    def fill(x,y,w,h,color):d.rectangle(box(x,y,w,h),fill=color)
    def text(x,y,label,size=10,col='white',width=140):
        fs=max(7,round(size*u))
        while fs>7 and face(fs).getlength(label)>width*u:fs-=1
        d.text(xy(x,y),label,font=face(fs),anchor='mm',fill=col,stroke_width=max(1,round(u*.6)),stroke_fill='black')
    def hit(x,y,w,h,cmd,n=0):a.buttons.append((*box(x,y,w,h),(cmd,n)))
    def btn(x,y,w,h,label,cmd,n=0,color='#434647',size=10):
        d.rounded_rectangle(box(x,y,w,h),max(2,round(4*u)),fill=color,outline='#959894',width=max(1,round(u)))
        text(x+w/2,y+h/2,label,size,width=w-3)
        if cmd:hit(x,y,w,h,cmd,n)
    def stamp():
        text(486,26,a.season.today.strftime('%d.%m.%Y'),11,width=100)
    if page=='viaggio':
        hit(0,0,640,480,'arrive');return out
    if page=='rampa':
        btn(430,409,99,23,'Indietro','return')
        btn(532,409,103,23,'Ricarica','reload')
        fill(0,441,640,39,dark)
        for i,(name,cmd,n) in enumerate([('Ufficio','return',0),('Design','department',2),('Fabbrica','department',0),('Tunnel','department',3),('Assembl.','department',4),('Magazzino','inventory',0),('Partenza','load_page',0)]):
            btn(2+91*i,444,89,20,name,cmd,n,green if i==6 and not ready(a) else '#761c16' if i==6 else '#313334')
        return out
    if page in ('garage_gp','setup_gp'):
        import treni
        w=weekend.entry(a,gp)
        step=weekend.stage(w)
        pair=seats(a)
        now=weekend.elapsed(w,step)+c.get('wait_ms',0)
        if 'live' in c:now+=weekend.progress(a)[0]
        state,air,track_temp,humidity,_=weekend.reading(weekend.weather(a,gp,w,step),now)
        rain=state==3
        results=weekend.tables(w)
        last=results[max(results)] if results else []
        def circuit(x,y,width,height):
            im=ImageOps.contain(a.skin.maps[gp],(round(width*u),round(height*u)),Image.Resampling.LANCZOS)
            out.paste(im,xy(x+(width-im.width/u)/2,y+(height-im.height/u)/2))
        if page=='garage_gp':
            text(75,14,a.season.today.strftime('%d.%m.%Y'),10)
            text(75,29,weekend.NAMES[step],10)
            if step<5:text(563,28,weekend.clock(weekend.LIMITS[step]-now),11)
            for x,y,label in ((53,74,f'{air} °C'),(116,74,f'{track_temp} °C'),(53,123,f'{humidity}%'),(116,123,'Pioggia' if rain else 'Secco')):
                text(x,y,label,10,width=53)
            for i,line in enumerate(last[:8]):
                text(241,56+11*i,str(i+1)+'  '+a.drivers[line[0]],9,width=119)
            hit(179,49,126,91,'gp_sessions')
            fill(493,49,125,91,dark)
            circuit(493,49,125,91)
            for i,car in enumerate(pair):
                text(357,76+i*32,'12T'[car],16,gold)
                for k,label in enumerate(('Gomme','Serbatoio')):
                    fill(380,64+i*32+15*k,66,10,green)
                    text(413,69+i*32+15*k,label,8,width=64)
                x=352*i
                a.skin.portrait(out,a.pair[i],box(x+1,420,30,30))
                text(x+16,465,'12T'[car],17,'black')
                best=next((r[1] for r in last if r[0]==a.pair[i]),0)
                text(x+62,469,prove.clock(best/1000) if best else '—',8,width=45)
                text(x+138,469,str(c.get('style',[0,0])[i]),9)
                text(x+264,473,'Box',9)
            for i,(x,width) in enumerate(((12,201),(423,205),(225,185))):
                if c['cars'][i]:hit(x,214,width,177,'setup',i)
            for x,label,cmd in ((7,'Officina','service_gp'),(167,'Gomme','tyres'),(327,'Tattiche','tactic'),(487,'Indietro','return_gp')):
                btn(x,397,146,21,label,cmd)
            return out
        car=a.boxcar
        row=settings(a,car)
        if getattr(a,'route_gp',False):
            fill(80,40,480,399,dark)
            circuit(90,50,460,330)
            laps,length,total=a.tracks[gp]
            text(320,393,f'{laps} giri   •   {length} m   •   {total/1000:.3f} km',13,width=400)
            btn(265,409,110,24,'Indietro','route_gp')
            return out
        for i,x in enumerate((476,512,550)):
            if 'parked' in c:
                fill(x,6,32,31,dark)
                text(x+16,21,'12T'[i],13,gold if i==car else '#737779')
            elif c['cars'][i]:hit(x,6,32,31,'setup',i)
            else:fill(x,6,32,31,dark)
            if i==car:d.rectangle(box(x,6,32,31),outline='white',width=max(1,round(u*2)))
            if 'parked' not in c and i!=car and c['cars'][i]:btn(457,354+25*i,56,17,'Copia','copy_setup',i,size=9)
        badge=a.skin.badges[a.team].resize((round(31*u),round(25*u)))
        out.paste(badge,xy(598,10))
        value=getattr(a,'mix_preview',None)
        if value is None:value=mixture(c,car)
        fill(325,76,130,50,dark)
        text(390,86,'Miscela',10,gold)
        text(350,115,'Magra',9)
        text(430,115,'Ricca',9)
        fill(325,99,128,3,'#696e70')
        fill(325+2*value,94,2,12,gold)
        for pos in range(65):hit(325+2*pos,76,2,50,'mix',pos)
        balance=getattr(a,'brakes_preview',None)
        if balance is None:balance=brakes(c,car)
        fill(325,214,130,50,dark)
        text(390,223,'Bilanciamento freni',10,gold,width=125)
        text(390,255,str(balance),10)
        fill(326,238,128,3,'#696e70')
        fill(389,232,2,14,'white')
        fill(326+balance*126/94,232,2,14,'#ff4538')
        for pos in range(95):hit(325+130*pos/95,214,130/95,50,'brakes',pos)
        fill(325,145,130,50,dark)
        ratios=gears(c,car)
        preview=getattr(a,'gear_preview',None)
        if preview is not None:move_gear(ratios,preview)
        for k,value in enumerate(ratios):
            y=145+10*k
            fill(325,y+4,128,2,'#696e70')
            fill(325+2*(value-1),y+1,2,7,gold)
            for pos in range(65):hit(325+2*pos,y,2,10,'gear',65*k+pos)
        for k,y in enumerate((76,145,214)):
            for j in range(2):hit(243,y+17+16*j,19,15,'adjust',2*k+1-j)
            text(252,y+9,str(row[k]),10)
            if k<2:
                import math
                angle=math.radians(row[k])
                d.line([xy(190,y+50),xy(190+45*math.cos(angle),y+50-45*math.sin(angle))],fill='white',width=max(1,round(2*u)))
                text(291,y+28,str(row[k])+'°',13,gold,width=46)
            else:
                fill(218,231,20,30,dark)
                fill(218,257-(row[k]-1)*1.6,20,4,gold)
        if car in pair:
            driver=pair.index(car)
            a.skin.portrait(out,a.pair[driver],box(335,356,75,77))
            hit(189,284,129,49,'tyres')
            if 'sets' in c:
                rack=c['sets'][driver]
                text(225,322,treni.label(rack,rack['plan'][0]),10)
            if step<5:
                totals=weekend.program(w,c,step)
                loaded=c.get('loaded',[v or 3 for v in totals])[driver]
                request=c.get('requested', [loaded,loaded])[driver]
                text(425,292,str(request),10,gold,width=22)
                for j in range(2):hit(434,300+16*j,18,16,'fuel',2*driver+1-j)
                btn(325,285,49,46,'Rifornisci','refuel',driver,size=9)
                text(546,313,str(loaded),13)
                text(600,313,str(totals[driver]),13)
        else:text(373,397,'Riserva',11,width=70)
        for x,y in ((120,77),(120,146),(120,215),(120,284)):
            text(x+27,y+24,'Pioggia' if rain else 'Secco',10,width=50)
        circuit(575,146,48,48)
        circuit(575,216,48,48)
        for y,label,cmd in ((351,'Carica','load_setup'),(374,'Salva','save_setup'),(403,'Predefinito','default_setup'),(432,'Indietro','return')):
            active=cmd!='load_setup' or str(car) in c.get('saved_setup',{})
            btn(531,y,100,20,label,cmd if active else None,color='#434647' if active else dark)
        if 'parked' in c:
            fill(416,340,110,88,dark)
            text(471,347,'Nuova uscita',9,gold)
            btn(420,354,24,22,'−','pit_laps',0)
            text(470,365,f'{totals[driver]} giri',10,gold,width=48)
            btn(496,354,24,22,'+','pit_laps',1)
            active=weekend.can_join(a,driver)
            btn(420,383,100,29,'Inizia' if active else 'Fine turno','start_driver' if active else None,driver,green if active else dark,12)
            elapsed,laps=weekend.progress(a)
            other=1-driver
            fill(12,457,616,22,dark)
            text(145,468,a.drivers[a.pair[other]],10,width=180)
            text(290,468,f'Giro {laps[other]} / {c["live"][1+other] or a.targets[other]}',10,gold)
            text(408,468,weekend.clock(a.samples[197]-a.samples[196]-elapsed),11)
            btn(474,458,153,20,'Prossimo passaggio','next_lap')
        btn(425,432,100,20,'Percorso','route_gp')
        return out
    if page!='tattica_gp':stamp()
    def conditions(climate,now,x,y):
        state,air,track_temp,humidity,rain=weekend.reading(climate,now)
        label=('Sereno','Nuvoloso','Pioggia')[state-1]
        text(x,y,f'{label}  •  {track_temp} °C',10,'#89cdff' if state==3 else 'white')
    icons={}
    def tyre_icon(x,y,wet):
        # Sagoma e battistrada dalla barra inferiore di Tattiche.
        l,t,r,b=box(x,y,20,19)
        key=wet,r-l,b-t
        if key not in icons:
            tyre=a.skin.team_scene(a.base_laps,a.team,102,c['cars']).crop((122,339,142,358))
            if wet:tyre=ImageOps.colorize(tyre.convert('L'),'#041d60','#a4ebff',mid='#1974ed',midpoint=48)
            mask=Image.new('L',(r-l,b-t))
            ImageDraw.Draw(mask).ellipse((0,0,r-l-1,b-t-1),fill=255)
            icons[key]=tyre.resize(mask.size,Image.Resampling.LANCZOS),mask
        tyre,mask=icons[key]
        out.paste(tyre,(l,t),mask)
        text(x+10,y+10,'R' if wet else 'S',9)
    def lights(trace,now):
        w=weekend.entry(a,gp)
        rows=(w or weekend.prepare(a,gp))['rows']
        climate=weekend.weather(a,gp,w,weekend.stage(w))
        conditions(climate,now,320,415)
        fill(103,434,433,42,dark)
        count=0
        for j,(team,active,wet) in enumerate(weekend.team_status(rows,trace,now,weather_data=climate)[1:]):
            count+=active
            x=108+39*j
            text(x+17,466,a.teams[team][:5],8,width=36)
            tyre_icon(x+1,437,wet)
            d.ellipse(box(x+24,442,9,9),fill='#ff3129' if active else '#3f4749')
        return count
    if page=='monitor_gp' and 'wall' in c:
        m=a.telemetry
        fill(91,16,458,444,dark)
        text(320,39,f'MURETTO   •   Giri {m[853]} / {a.tracks[gp][0]}   •   '+weekend.clock(m[863]),14,gold,428)
        for i in range(2):
            x=102+223*i
            fill(x,60,213,330,'#292d30')
            fill(x,60,213,33,'#20376a')
            text(x+106,76,a.drivers[a.pair[i]],13,width=195)
            status,laps,last,best,stop,fuel,speed,tyres,engine,pit=m[400+10*i:410+10*i]
            text(x+106,111,'Ai box' if pit and status==1 else ('Non qualificato','In pista','Ritirato','Arrivato')[status],12,gold)
            if not status:continue
            data=[('Giri completati',str(laps)),('Ultimo giro',prove.clock(last/1000) if last else '—'),
                  ('Migliore',prove.clock(best/1000) if best else '—'),
                  ('Prossima sosta',str(stop) if status==1 and laps<stop<=a.tracks[gp][0] else '—'),
                  ('Carburante',f'{fuel/10000:.1f} L'),('Velocità',f'{speed} km/h'),
                  ('Gomme',str(tyres)+'%'),('Motore',str(engine)+'%')]
            for j,(label,val) in enumerate(data):
                y=139+24*j
                text(x+60,y,label,11,width=112)
                text(x+164,y,val,11,gold,90)
            if status==1 and not m[852]:
                text(x+106,338,'Stile '+format(c['wall'][-1][i],'+d'),12)
                for j,label in enumerate(('Prudente','Aggressivo')):
                    btn(x+7+j*102,353,96,26,label,'wall_style',2*i+j,size=11)
        text(320,401,'TV',9,'#929799')
        if not m[852]:btn(102,414,210,30,'Giro successivo','wall_next',0,green,12)
        btn(325,414,213,30,'Risultati' if m[852] else 'Completa gara','wall_finish',size=12)
        return out
    if page=='monitor_gp':
        state=c['live']
        fill(101,10,443,415,dark)
        elapsed,laps=weekend.progress(a)
        now=a.samples[196]+elapsed
        count=lights(a.samples,now)
        text(320,30,'MONITOR    '+weekend.clock(a.samples[197]-now)+f'    •    {count} avversari in pista',14,gold,410)
        for i,total in enumerate(a.targets):
            x=110+214*i
            fill(x,54,205,296,'#282c2e')
            fill(x,54,205,30,'#20376a')
            text(x+102,69,a.drivers[a.pair[i]],13,width=194)
            end=state[1+i] or total
            lap=laps[i]
            empty=a.tank[6+i] and (lap>=a.tank[8+i] if 'stagger' in c else lap>a.tank[8+i])
            status='Serbatoio vuoto' if empty else 'Ai box' if lap==end else 'Rientro richiesto' if state[1+i] else 'Giro di uscita' if lap<=1 else 'In pista'
            if lap==end and a.samples[306+i]:status=('','Tempo scaduto','Incidente')[a.samples[306+i]]
            text(x+102,110,status,12,gold,190)
            if weekend.can_service(a,i):
                btn(x+25,250 if 'parked' in c else 295,155,28,'Assetto e gomme','pit_setup',i)
            if weekend.can_join(a,i):
                btn(x+25,295,155,28,'Inizia','start_driver',i,green,12)
            if total and not lap and not empty:
                text(x+102,145,'Uscita dai box',12)
                if not state[1+i]:btn(x+25,295,155,28,'Garage','recall',i)
            if total and lap and not empty:
                off=98*i+2+3*(lap-1)
                ms,fuel,life=a.samples[off:off+3]
                text(x+102,145,f'Giro {lap} / {end}',13)
                text(x+102,181,prove.clock(ms/1000),17)
                text(x+102,224,f'Benzina   {fuel/10000:.1f} L',12)
                text(x+102,253,f'Gomme   {life}%',12)
                delay=a.samples[242+32*i+lap-1]
                if delay:text(x+102,276,f'Traffico  +{delay/1000:.3f} s',10,gold)
                if lap<end and not state[1+i]:btn(x+25,295,155,28,'Garage','recall',i)
        preview=getattr(a,'brakes_preview',None)
        values=[brakes(c,car) for car in seats(a)] if preview is None else [preview]*2
        text(165,337,'Freni squadra',11,gold,107)
        fill(228,336,188,3,'#696e70')
        fill(322,330,1,15,'white')
        for i,value in enumerate(values):
            fill(228+2*value,329+8*i,3,8,'#ff4538' if not i else gold)
            text(445+45*i,337,str(value),11,'#ff6558' if not i else gold)
        for pos in range(95):hit(228+2*pos,326,2,23,'brakes',pos)
        # Il monitor TV è solo una cornice, senza area interattiva.
        fill(267,351,106,22,'#36383a')
        fill(271,354,98,16,'#111315')
        text(320,362,'TV',10,'#929799')
        btn(110,375,198,30,'Prossimo passaggio' if 'stagger' in c else 'Giro successivo','next_lap',0,green,12)
        btn(323,375,207,30,'Completa uscita','finish_live',0,'#434647',12)
        return out
    if page=='tattica_gp':
        w=weekend.entry(a,gp)
        step=weekend.stage(w)
        totals=weekend.program(w,c,step)
        loaded=c.get('loaded',[v or 3 for v in totals])
        requested=c.get('requested',loaded)
        now=weekend.elapsed(w,step)+c.get('wait_ms',0)
        rows=(w or weekend.prepare(a,gp))['rows']
        trace=weekend.forecast(a,w,step,rows)
        climate=weekend.weather(a,gp,w,step)
        conditions(climate,now,485,50)
        import annata
        points=dict(annata.results(a)['drivers'])
        table=weekend.tables(w).get(step,[])
        reports=(w or {}).get('reports',{}).get(str(step),[])
        limits=weekend.lap_limits(w,c,step)
        text(486,27,weekend.clock(weekend.LIMITS[step]-now),13,width=100)
        text(485,13,'Tempo rimasto',8)
        text(313,29,weekend.NAMES[step],11,gold)
        skipped=step in c.get('skip',[])
        ready_count=0
        for i,total in enumerate(totals):
            y=122*i
            car=seats(a)[i]
            fault=sinistri.faults(a,car)
            driver=a.pair[i]
            name=a.drivers[driver]
            fill(119,66+y,21,19,'#ffde28')
            text(130,76+y,'12T'[car],12)
            text(186,75+y,name,9,width=81)
            for x,v in zip((310,408,508),settings(a,car)[:3]):text(x,75+y,str(v),10)
            pos,best=next(((j,r[1]) for j,r in enumerate(table,1) if r[0]==driver),(0,0))
            text(125,121+y,str(pos) if best else '–',9)
            text(189,121+y,name,9,width=78)
            text(244,121+y,str(points.get(driver,0)),9,width=18)
            text(450,121+y,str(sum(r[2+i]>0 for r in reports)),9,width=25)
            lead=table[0][1] if table else 0
            gap=f'+{(best-lead)/1000:.3f}' if best and lead else '–'
            text(414,121+y,gap,9,width=36)
            speed=f'{a.tracks[gp][1]*3600/best:.0f}' if best else '–'
            text(267,121+y,speed,8,width=23)
            text(309,121+y,prove.clock(best/1000) if best else '–',9,width=57)
            text(365,121+y,prove.clock(lead/1000) if lead else '–',9,width=50)
            text(514,121+y,str(limits[i]),10)
            text(483,121+y,str(12-limits[i]),10)
            text(348,141+y,'Giri lanciati',9)
            text(348,157+y,str(total-2) if total else '–',11,width=22)
            if limits[i]>=3:
                hit(365,146+y,21,23,'laps',2*i+1)
                hit(386,146+y,21,23,'laps',2*i)
            hit(118,146+y,108,23,'setup',car)
            can_start=total and not fault and not skipped
            d.ellipse(box(248,150+y,14,14),fill='#ff3c26' if can_start else '#56091a')
            text(296,157+y,'Danni' if fault else 'Box pronto' if can_start else 'Fermo',9,width=71)
            btn(419,146+y,107,23,'Inizia','start_driver' if can_start else None,i,'#444a49' if can_start else '#242626',12)
            ready_count+=bool(can_start)
        for j,(team,active,wet) in enumerate(weekend.team_status(rows,trace,now,c.get('sets'),climate)):
            x=117+35*j
            badge=a.skin.badges[team].resize((round(27*u),round(26*u)))
            out.paste(badge,xy(x,301))
            d.ellipse(box(x+9,329,8,8),fill='#ff3029' if active else '#393e40')
            tyre_icon(x+5,339,wet)
            if active:text(x+25,334,str(active),8,width=9)
        fill(113,360,296,62,dark)
        for i in range(2):
            y=363+29*i
            text(125,y+12,str(i+1),11,gold)
            btn(138,y,22,23,'−','fuel',2*i)
            text(193,y+12,f'{loaded[i]} → {requested[i]} giri',9,'#ff7979' if loaded[i]<totals[i] else 'white',63)
            btn(226,y,22,23,'+','fuel',2*i+1)
            btn(251,y,68,23,'Rifornisci','refuel',i)
            btn(322,y,20,23,'−','style',2*i)
            text(365,y+12,f'Stile {c.get("style",[0,0])[i]:+d}',8,gold,44)
            btn(388,y,20,23,'+','style',2*i+1)
        btn(420,364,103,23,'Via insieme' if ready_count==2 else 'Via','live' if ready_count else None,0,green if ready_count else dark,11)
        btn(420,395,103,23,'Annulla','return_gp',size=11)
        btn(115,430,119,24,'Gomme','tyres')
        btn(238,430,128,24,'Garage','boxes')
        if now+60000<weekend.LIMITS[step]:btn(370,430,154,24,'Attendi 1 min','wait_track')
        return out
    if page=='ufficio_gp':
        w=weekend.entry(a,gp)
        step=weekend.stage(w)
        now=weekend.elapsed(w,step)+c.get('wait_ms',0)
        state,air,track_temp,humidity,_=weekend.reading(weekend.weather(a,gp,w,step),now)
        text(145,84,f'{air} °C',12)
        text(209,84,f'{track_temp} °C',12)
        text(145,134,f'{humidity}%',12)
        text(209,134,('Sereno','Nuvoloso','Pioggia')[state-1],10,width=54)
        track=ImageOps.contain(a.skin.maps[gp],(round(126*u),round(90*u)),Image.Resampling.LANCZOS)
        out.paste(track,xy(468-track.width/u/2,104-track.height/u/2),track if track.mode=='RGBA' else None)
        if w:
            results=weekend.tables(w)
            last=max(results)
            text(310,66,weekend.NAMES[last],10,gold)
            offset=getattr(a,'gp_scroll',0)%24
            for k,line in enumerate(results[last][offset:offset+6]):
                text(281,80+k*12,str(offset+k+1)+' '+a.drivers[line[0]],9,width=68)
                text(346,80+k*12,prove.clock(line[1]/1000) if line[1] else '—',9,width=52)
            hit(375,56,17,42,'scroll_gp',-6)
            hit(375,106,17,46,'scroll_gp',6)
        for i,y in enumerate((166,201,241,276,316,351)):
            if i in (0,1,2,4) and i>=step:
                hit(431,y,30,29,'skip',i)
            if i in c.get('skip',[]):
                fill(433,y+1,26,26,dark)
                for x,dx in ((436,20),(456,-20)):
                    d.line([xy(x,y+5),xy(x+dx,y+23)],fill='#ee2029',width=max(2,round(4*u)))
            if i==step:
                sprite=a.skin.car.convert('RGBA')
                if a.skin.car.mode=='RGB':sprite.putalpha(sprite.convert('L').point(lambda v:255 if v else 0))
                car=ImageOps.contain(sprite,(round(47*u),round(23*u)),Image.Resampling.LANCZOS)
                out.paste(car,xy(386-car.width/u/2,y+14-car.height/u/2),car)
                label='FINE' if i==3 and not any(weekend.plan(w)) else 'INIZIA'
                fill(466,y+2,65,24,'#111312')
                text(498,y+14,label,15,'#52d85c',61)
                hit(466,y,65,28,'gp_run',i)
        if step==5:btn(213,435,216,26,'Muretto gara','wall',0,green,12)
        if step==3:
            for i,v in enumerate(weekend.plan(w)):
                x=105+218*i
                btn(x,440,28,26,'−','laps',2*i)
                text(x+106,453,f'Pilota {i+1}   {v} / {weekend.remaining(w)[i]} giri',11,width=149)
                btn(x+184,440,28,26,'+','laps',2*i+1)
        for x,label,cmd in [(110,'Statistiche','gp_sessions'),(213,'Tattiche','tactic'),(329,'Garage','boxes'),(432,'Indietro','return')]:
            btn(x,401,100,21,label,cmd)
        return out
    if page in ('vetture','box_gp'):
        for i in range(3):
            y=55+105*i
            btn(401,y+2,35,30,'12T'[i],'car' if page=='vetture' else ('boxcar' if c['cars'][i] else None),i,'#bba42b' if c['cars'][i] else '#3f4040',16)
            if page=='box_gp' and c['cars'][i]:
                pair=seats(a)
                faults=sinistri.faults(a,i)
                fill(440,y,103,95,dark)
                label='Pilota '+str(pair.index(i)+1) if i in pair else 'Riserva'
                text(490,y+12,label+'  •  '+str(len(faults))+' danni',10,gold,98)
                if i==a.boxcar and faults:
                    t=faults[a.load_part%len(faults)]
                    k=sinistri.key(a,i,t)
                    cost,minutes=sinistri.quote(a,k,t)
                    text(491,y+31,sinistri.NAMES[t],10,width=96)
                    text(491,y+48,f'{a.wear[k]}%   {cost-sinistri.credit(a,t,cost):,}',9,width=96)
                    btn(442,y+61,98,23,f'Ripara  {minutes} min','repair',t)
                elif i==a.boxcar and i not in pair:
                    for j in range(2):btn(442,y+30+29*j,98,23,'Assegna pilota '+str(j+1),'assign',j)
                elif i!=a.boxcar:btn(442,y+44,98,25,'Seleziona','boxcar',i)
                else:text(490,y+51,'Pronta',11)
            else:text(490,y+22,'A bordo' if c['cars'][i] else 'In sede',11)
            for k,(x,z) in enumerate([(371,62),(182,20),(345,55),(265,56),(250,22),(277,43),(303,68),(213,65),(229,32)]):
                hit(x,y+z,23,17,'inspect',9*i+k)
        fill(103,371,337,60,dark)
        fill(442,368,101,65,dark)
        if page=='vetture':
            j,i=a.inspect;uid=a.fitted[j][i]
            text(270,385,'Vettura '+'12T'[j]+'   /   '+production.PARTS[i],12,gold,323)
            text(270,411,('Pezzo #'+str(uid)+'   •   Qualità '+str(production.warehouse(a)[uid-1].qualita)) if uid else 'Componente di serie',11)
            btn(447,384,90,20,'Indietro','return')
            btn(447,407,90,20,'Annulla','return')
        else:
            btn(250,440,140,24,'Garage','boxes')
            w=weekend.entry(a,gp)
            step=weekend.stage(w)
            now=weekend.elapsed(w,step)+c.get('wait_ms',0)
            remaining=weekend.clock(weekend.LIMITS[step]-now) if step<5 else 'Pre-gara'
            text(267,383,getattr(a,'box_notice','') or 'Vettura '+'12T'[a.boxcar]+'   •   '+remaining+'   •   Lavori '+str(c.get('service_min',0))+' min',11,gold,320)
            btn(108,397,28,26,'‹','cycle',-1)
            btn(406,397,28,26,'›','cycle',1)
            if c['parts']:
                uid=c['parts'][a.load_part%len(c['parts'])]
                unit=production.warehouse(a)[uid-1]
                if str(uid) in a.wear:
                    cost,minutes=sinistri.quote(a,str(uid),sinistri.TYPES[unit.indice])
                    btn(139,397,264,26,f'Ripara #{uid}   {cost:,}   {minutes} min','restore_spare',uid)
                else:btn(139,397,264,26,'Monta '+production.PARTS[unit.indice]+' #'+str(uid)+'   2 min','swap',uid)
            else:text(270,410,'Nessun ricambio')
            btn(447,372,90,23,'Tipi di gomme','tyres')
            btn(447,398,90,23,'Indietro','return_gp')
        return out
    if page=='gomme':
        for j,row in enumerate(c['tyres']):
            x=j*247
            text(198+x,71,a.drivers[a.pair[j]],12,width=158)
            for k in range(10):
                lit=k<sum(row[:4]) if k<9 else row[4]>0
                d.ellipse(box(x+125+15*k,135,7,7),fill='#2cdf4f' if lit else '#ba2125')
            for k,n in enumerate(row):
                y=156+26*k
                btn(x+116,y,19,19,'−','tyre',j*10+2*k,'#7c1426')
                btn(x+136,y,19,19,'+','tyre',j*10+2*k+1,'#7c1426')
                text(x+181,y+10,str(n),11,gold,36)
                text(x+246,y+10,('Slick '+'ABCD'[k] if k<4 else 'Pioggia'),10,width=70)
        btn(435,300,103,23,'Indietro','return')
        btn(435,325,103,23,'Annulla','return')
    else:
        fill(104,12,254,28,'#393938')
        text(224,26,production.PARTS[a.load_part].upper(),16,'white',230)
        hit(170,70,80,23,'bulk',0);hit(394,70,80,23,'bulk',1)
        for i in range(5):
            text(276+23*i,82,'★',16,gold if i<a.stars else '#565656')
            hit(265+23*i,70,22,23,'stars',i+1)
        for side in range(2):
            x=111+218*side
            data=items(a,side)
            pos=min(a.offsets[side],max(0,len(data)-2))
            fill(x+15,100,187,125,'#282a2b')
            for j,unit in enumerate(data[pos:pos+2]):
                y=102+j*62
                px,py=AREAS[a.load_part]
                px=max(215,min(px,401));py=max(323,min(365,py))
                thumb=a.skin.pcx[91].crop((px-23,py-266,px+23,py-220))
                left,top,right,bottom=box(x+18,y+3,52,52)
                out.paste(thumb.resize((right-left,bottom-top),Image.Resampling.LANCZOS),(left,top))
                text(x+44,y+47,f'#{unit.id:03}',9,gold)
                hit(x+17,y,54,55,'move',unit.id)
                text(x+135,y+15,production.PARTS[a.load_part],10,width=116)
                text(x+135,y+37,'★'*unit.qualita or 'N/D',14,gold,116)
                hit(x+72,y,124,55,'move',unit.id)
            hit(x,98,14,54,'scroll',side*2);hit(x,166,14,61,'scroll',side*2+1)
        fill(105,235,434,62,'#191919')
        used,total=volume(a),capacity(a)
        text(155,246,'Volume carico',9)
        for i in range(27):fill(206+i*9,240,8,12,'#ffb531' if i*total<used*27 else '#443927')
        text(493,246,'COMPLETO' if used>=total else f'{used} / {total}',9,gold,85)
        labels=('Ala ant.','Ala post.','Musetto','Fiancate','Cofano','Scocca','Fondo','Post.','Serbatoio')
        for k,name in enumerate(labels):
            btn(106+k%5*60,258+k//5*20,58,18,name,'load_part',k,green if items_for(a,k) else '#802323',8)
        btn(347,278,57,18,'Gomme','load_page',1,green if all(sum(r[:4])==9 and r[4] for r in c['tyres']) else '#802323',8)
        for j in range(3):btn(438+j*34,261,32,31,'12T'[j],'load_page',2,'#ac9626' if c['cars'][j] else '#484848',16)
        btn(434,300,104,22,'Vetture','load_page',2,'#103a79')
        btn(434,324,104,22,'Gomme','load_page',1,'#103a79')
    for k,(x,z) in enumerate(AREAS):
        hit(x-12,z-9,24,17,'load_part',k)
        if page=='carico' and k==a.load_part:
            d.rounded_rectangle(box(x-12,z-9,24,17),round(4*u),outline='#ff5036',width=max(1,round(2*u)))
    btn(109,407,101,22,'Setup','department',4)
    btn(214,407,104,22,'Annulla','return')
    reason=ready(a)
    btn(321,407,103,22,'Partenza',None if reason else 'depart',0,'#424647' if reason else green)
    if a.season.today<a.season.dates[gp]:
        hit(433,11,106,28,'advance_load')
        btn(433,351,105,24,'Data ›','advance_load')
    else:
        track=a.skin.maps[gp].copy()
        track.thumbnail((round(99*u),round(56*u)))
        out.paste(track,xy(436,369),track if track.mode=='RGBA' else None)
    text(486,360 if a.season.today==a.season.dates[gp] else 396,a.pages[0][gp],10,gold,102)
    fill(90,446,466,33,'#202223')
    tyres,fuel=forniture.travel_quote(a)
    text(323,454,reason or 'Pronto per la partenza',10,gold,450)
    text(323,469,f'Gomme {tyres[2]:,}    Carburante {fuel[2]:,}    Totale {tyres[2]+fuel[2]:,}',10,'white',450)
    return out

def items_for(a,k):
    units=production.warehouse(a)
    return any(units[uid-1].indice==k for uid in a.cargo['parts'])
