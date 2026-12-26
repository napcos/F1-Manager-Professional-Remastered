"""Treni numerati per pilota. Il numero 10 rappresenta la scorta R."""
from PIL import Image,ImageDraw
from classic import italic,menu_bar

def types(row):
    return [t for t,n in enumerate(row[:4],1) for _ in range(n)]+[5]

def label(r,n):
    return 'R' if n==10 else 'ABCD'[r['types'][n-1]-1]+str(n)

def choices(r):
    return [n for n,t in enumerate(r['types'],1) if t==5 or not r['lock'] or r['lock']==t]

def suggest(r,preferred):
    order=sorted(choices(r),key=lambda n:(r['types'][n-1]!=preferred,-r['life'][n-1],n))
    same=[n for n in order if r['types'][n-1]==preferred] or order
    r['plan']=(same*3)[:3]

def init(a,rows):
    c=a.cargo
    if 'sets' not in c:
        c['sets']=[]
        for i,row in enumerate(c['tyres']):
            t=types(row)
            r=dict(types=t,life=[100]*10,wet=row[4],lock=0)
            preferred=rows[i][5]
            if len(a.weekends.get(str(c['gp']),{}).get('sessions',[]))==2 and preferred in t[:9]:
                r['lock']=preferred
            suggest(r,preferred)
            c['sets'].append(r)
    return c['sets']

def validate(c):
    if 'sets' not in c:return
    racks=c['sets']
    if not c['away'] or type(racks)!=list or len(racks)!=2:raise ValueError('Deposito gomme')
    for r,row in zip(racks,c['tyres']):
        if (type(r)!=dict or r.get('types')!=types(row) or any(type(t)!=int for t in r['types']) or type(r.get('wet'))!=int or not 1<=r['wet']<=row[4]
            or type(r.get('lock'))!=int or r['lock'] not in [0]+r['types'][:9]
            or type(r.get('life'))!=list or len(r['life'])!=10 or any(type(v)!=int or not 0<=v<=100 for v in r['life'])
            or type(r.get('plan'))!=list or len(r['plan'])!=3 or any(type(n)!=int or n not in choices(r) for n in r['plan'])):
            raise ValueError('Strategia gomme non valida')

def session_seed(seed,gp,w,phase,key):
    offset={'fp2':1,'fp3':2,'warmup':3,'1':4+len(w.get('runs',[]))}.get(key,0)
    if phase==0:offset+=17*len(w.get("practice_history",{}).get(key,[]))
    return (seed+gp+offset*65537)&0xffffffff

def run(a,w,phase,key,stint,tank,monitor,climate):
    import native
    rows=w['rows']
    args=(a.lap_data,a.gp_index,phase,session_seed(a.seed,a.gp_index,w,phase,key),rows)
    if not a.cargo:return native.weekend(*args)
    racks=init(a,rows)
    staff=a.engineers.pit_staff(a)
    buffers=[]
    for row,r in zip(rows,racks):
        idx=r['plan'][0]-1
        row[5:7]=[r['types'][idx],r['life'][idx]]
        buffers.append(r['types']+r['life']+r['plan']+[r['wet']]+staff)
    import partenza
    gears=[partenza.gears(a.cargo,car) for car in partenza.seats(a)]
    mix=[partenza.mixture(a.cargo,car) for car in partenza.seats(a)]
    brakes=[partenza.brakes(a.cargo,car) for car in partenza.seats(a)]
    history_brakes=a.cargo.get('brake_log',[[],[]])
    for i,seq in enumerate(history_brakes):
        if seq:brakes[i]=seq[0][1]
    result=native.weekend(*args,buffers,stint,tank,monitor,climate,gears,mix,brakes,
                          [seq[1:] for seq in history_brakes])
    history=[]
    for row,r,buf in zip(rows,racks,buffers):
        if not stint[len(history)]:
            history.append(None);continue
        history.append(dict(plan=r['plan'][:1+(row[17] if phase==2 else 0)],before=r['life'],after=buf[10:20]))
        r['life']=buf[10:20];r['wet']=buf[23]
        if phase==1 and row[5]!=5:r['lock']=row[5]
        if phase<2:suggest(r,row[5])
    if phase==0:w.setdefault("practice_history",{}).setdefault(key,[]).append(history)
    if phase==1:w.setdefault('qual_history',[]).append(history)
    w.setdefault('tyre_history',{})[key]=history
    return result

def open_page(a,origin):
    import weekend
    a.gp_index=a.cargo['gp']
    w=weekend.entry(a,a.gp_index) or weekend.prepare(a,a.gp_index)
    init(a,w['rows'])
    a.tyre_origin=origin;a.tyre_slot=[0,0];a.screen='treni'

def action(a,cmd,n):
    if cmd=='back_tyres':a.screen=a.tyre_origin;return
    if 'parked' in a.cargo and n//(3 if cmd=='slot' else 10)!=a.cargo['parked']:return
    if cmd=='slot':
        i,k=divmod(n,3)
        a.tyre_slot[i]=k
    if cmd=='set':
        i,k=divmod(n,10)
        r=a.cargo['sets'][i]
        if k+1 in choices(r):
            r['plan'][a.tyre_slot[i]]=k+1
            a.store()

def draw(a,W,H):
    w=a.weekends.get(str(a.gp_index),{})
    import weekend
    index=weekend.stage(w)
    phase=(0,0,0,1,0,2)[index]
    u=min(W/1440,H/810)
    out=a.skin.wide(W,H)
    def xy(x,y):return round(W/2+(x-720)*u),round(H/2+(y-405)*u)
    def rect(x,y,b,h):return (*xy(x,y),*xy(x+b,y+h))
    a.skin.panel(out,rect(42,32,1356,744))
    d=ImageDraw.Draw(out)
    gold='#ffcb66'
    def txt(x,y,t,size=21,color='white',width=520):
        fs=round(size*u)
        while fs>7 and italic(fs).getlength(t)>width*u:fs-=1
        d.text(xy(x,y),t,font=italic(fs),fill=color,anchor='mm',stroke_width=1,stroke_fill='#151117')
    def btn(x,y,b,h,t,cmd,n=0,active=False):
        l,z,r,q=rect(x,y,b,h)
        im=menu_bar(r-l,q-z,active,False)
        out.paste(im,(l,z),im)
        txt(x+b/2,y+h/2,t,19,gold if active else 'white',b-18)
        a.buttons.append((l,z,r,q,(cmd,n)))
    txt(248,83,'TIPI DI GOMME',32,gold)
    txt(745,83,a.pages[0][a.gp_index]+'   /   '+weekend.NAMES[index],25)
    btn(1136,55,218,49,'Indietro','back_tyres')
    for i,r in enumerate(a.cargo['sets']):
        x=72+i*665
        a.skin.panel(out,rect(x,128,630,550))
        driver=w['rows'][i][1] if w else a.pair[i]
        txt(x+315,164,a.drivers[driver],25,gold)
        if a.cargo.get('parked',i)!=i:
            txt(x+315,403,'In pista',25,gold)
            continue
        slots=1+(w['rows'][i][17] if phase==2 else 0)
        for k in range(slots):
            name=('Partenza' if phase==2 else 'In pista') if k==0 else f'Sosta {k}'
            btn(x+15+k*201,201,196,48,name+'  '+label(r,r['plan'][k]),'slot',3*i+k,k==a.tyre_slot[i])
        for j in range(10):
            n=j+1
            xx=x+22+300*(j//5);y=280+j%5*61
            allowed=n in choices(r)
            selected=r['plan'][a.tyre_slot[i]]==n
            shade='#673479' if selected else '#34393e' if allowed else '#1c1e20'
            d.rounded_rectangle(rect(xx,y,285,51),round(5*u),fill=shade,outline=gold if selected else '#636465')
            if allowed:a.buttons.append((*rect(xx,y,285,51),('set',10*i+j)))
            txt(xx+45,y+25,label(r,n) if n<10 else f"R ×{r['wet']}",20,gold if selected else 'white' if allowed else '#858585',80)
            value=r['life'][j]
            d.rectangle(rect(xx+89,y+18,108,15),fill='#121416')
            if value:d.rectangle(rect(xx+89,y+18,1.08*value,15),fill=('#53bd62' if value>=70 else '#e4a432' if value>=33 else '#dc5347') if allowed else '#515457')
            txt(xx+242,y+25,str(value)+'%',18,'white' if allowed else '#858585')
        txt(x+315,627,'Mescola di qualifica   '+('ABCD'[r['lock']-1] if r['lock'] else '—'),19,gold)
    txt(720,723,'Seleziona la fase e poi il treno. Il 100% indica gomme nuove.',19,'white',1130)
    return out
