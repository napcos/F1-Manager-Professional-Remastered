"""Ordini 1997. Le consegne si ricavano dalle date anche dopo il caricamento."""
from datetime import date,timedelta
from PIL import Image,ImageDraw
from hd import face
from economy import money

import native,forniture

# Manteniamo gli indici della 0.3.15 per gli ordini salvati.
PARTS=('Ala anteriore','Ala posteriore','Musetto','Fiancate','Cofano','Monoscocca','Fondo piatto','Posteriore','Serbatoio')
SLOTS=(1,8,0,3,4,2,5,6,7)

def setup(a,settings=None):
    a.fitted=[[0]*9 for _ in range(3)]
    a.selection={}
    a.draft=[[0,0] for _ in PARTS]
    a.priority=[2]*9
    a.quota=[109]*9
    def axes(name,count):
        rows=(settings or {}).get(name,[[0,0] for _ in range(count)])
        if type(rows)!=list or len(rows)!=count or any(
                type(r)!=list or len(r) not in (2,4) or any(type(v)!=int or not 0<=v<=limit
                    for v,limit in zip(r,(64,64) if len(r)==2 else (160,160,160,80)))
                for r in rows):raise ValueError('Parametri progetto')
        return rows
    a.design_axes=axes('design_axes',9)
    a.lot_axes=axes('lot_axes',len(a.orders))
    a.design_due=(settings or {}).get('design_due',{})
    if type(a.design_due)!=dict or any(k not in {str(i) for i in range(9)} or
            type(v)!=str or not date(1997,1,1)<=date.fromisoformat(v)<=date.max
            for k,v in a.design_due.items()):raise ValueError('Consegna progetto')
    a.material=3
    a.resources=0
    a.specs=[None]*len(a.orders)
    a.designs=[[True,0,1] for _ in PARTS]
    if settings:
        m,x=settings['material'],settings['resources']
        if not (1<=m<=5 and 0<=x<=75 and len(settings['specs'])==len(a.orders)
                and len(settings['designs'])==9):raise ValueError('Configurazione non valida')
        a.material,a.resources=m,x
        a.specs=settings['specs']
        a.designs=settings['designs']

    a._warehouse=None
    a.service_page=None
    a.discard_pending=None
    a.scrapped=set()
    removed=(settings or {}).get('scrapped',[])
    if type(removed)!=list or any(type(v)!=int for v in removed):raise ValueError('Scarti')
    if not set(removed)<={u.id for u in warehouse(a) if u.presente}:raise ValueError('Matricola scartata')
    a.scrapped=set(removed)
    units=warehouse(a)
    import sinistri
    sinistri.restore(a,settings)
    if settings and 'ids' in settings:
        ids=settings['ids']
        if not isinstance(ids,list) or any(type(i)!=int for i in ids) or ids!=[u.id for u in units]:
            raise ValueError('Identificativi del magazzino incoerenti')

    if settings and 'fitted' in settings:
        a.fitted=native.garage(units,settings['fitted'])[0]

def loaded(a):
    return set(a.cargo['parts']) if getattr(a,'cargo',None) else set()

def available(a,index):
    units=warehouse(a)
    free=native.garage(units,a.fitted)[2]
    taken=loaded(a)
    return [u for u,k in zip(units,free) if k==index and u.id not in taken and str(u.id) not in a.wear]

def selected(a,i):
    options=available(a,i)
    return options[a.selection.get(i,0)%len(options)] if options else None

def fit(a,i,uid):
    if uid in a.scrapped or uid in loaded(a) or str(uid) in a.wear:return False
    result=native.garage(warehouse(a),a.fitted,(a.vehicle,i,uid))
    if result is None:return False
    old=a.fitted
    a.fitted=result[0]
    try:
        a.store()
    except Exception:
        a.fitted=old
        raise

    a.selection.pop(i,None)
    return True

def snapshot(a):
    state=dict(material=a.material,resources=a.resources,specs=a.specs,designs=a.designs)
    state.update(setups=a.setups,seed=a.seed,dimensions=a.dimensions,lots=a.lots,fitted=a.fitted)
    if a.tech_months:state['tech_months']=a.tech_months
    if any(map(any,a.design_axes)):state['design_axes']=a.design_axes
    if any(map(any,a.lot_axes)):state['lot_axes']=a.lot_axes
    if a.design_due:state['design_due']=a.design_due
    if a.drag:state['drag']=a.drag
    if a.research:state['research']=a.research
    if a.scrapped:state['scrapped']=sorted(a.scrapped)
    if a.usage:state['usage']=a.usage
    if a.spare_engines:state['spare_engines']=a.spare_engines
    if a.cover:state['cover']=a.cover
    if a.wear:state['wear']=a.wear
    if a.orders:state['ids']=[u.id for u in warehouse(a)]
    return state

from collections import namedtuple
Unit=namedtuple('Unit','id tipo giorno prezzo presente qualita durata indice lotto')
def warehouse(a):
    epoch=date(1996,12,31)
    day=(a.season.today-epoch).days
    if len(a.orders)!=len(a.specs):raise ValueError('Specifiche incomplete')
    rows=[]
    for row,spec in zip(a.orders,a.specs):
        start,i,n,price,days=row
        extra=(0,)*6
        if spec is not None:
            material,resources,quality,(own,revision,grade)=spec
            if type(own)!=bool or type(material)!=int or not 1<=material<=5:
                raise ValueError('Specifica non valida')
            extra=(material,resources,quality,int(own),revision,grade)
        rows.append(((date.fromisoformat(start)-epoch).days,i,n,price,days,*extra))
    key=(day,tuple(rows))
    if a._warehouse is None or a._warehouse[0]!=key:
        raw=native.inventory(day,rows)
        origin=[(row[1],j) for j,row in enumerate(rows) for _ in range(row[2])]
        a._warehouse=(key,tuple(Unit(*item,*src) for item,src in zip(raw,origin,strict=True)))
    if a.scrapped:
        return tuple(u._replace(presente=False) if u.id in a.scrapped else u for u in a._warehouse[1])
    return a._warehouse[1]

def latest(a,index):
    return next((u for u in reversed(warehouse(a)) if u.indice==index and u.presente),None)

def source_spec(a,index):
    u=latest(a,index)
    return a.specs[u.lotto] if u else None

def supplier(a):
    deal=a.deals.get('12')
    return a.finance.sponsors[deal[0]][:2] if deal else ('Senza contratto',1)

def quote(a):
    head=a.engineers.heads[1]
    rating=a.engineers.people[head].rating if head is not None else 1
    return native.part_quote(a.finance.rates[SLOTS[a.part]],a.finance.workforce[a.team],
                             rating,a.material,a.resources,a.designs[a.part][2],supplier(a)[1])

def breakdown(a,price,quality):
    return native.factory_cost(price,a.production[a.part],quality,*forniture.coverage(a,12),a.cash.balance)

def provenance(design):
    if design is None:return 'Origine ignota'
    own,rev,_=design
    return ('Fatto da noi' if own else 'Esterno')+('  /  Miglioria '+str(rev) if rev else '  /  Base')

def active(a):
    if a.orders and warehouse(a)[-1].id not in a.scrapped and not warehouse(a)[-1].presente:return a.orders[-1]

def stock(a):
    units=warehouse(a)
    counts=native.garage(units,a.fitted)[1]
    for unit in units:
        if str(unit.id) in a.wear and unit.id not in loaded(a) and not any(unit.id in row for row in a.fitted):counts[unit.indice]-=1
    for uid in loaded(a):counts[units[uid-1].indice]-=1
    return counts

def restore(a,rows):
    a.orders=[]
    last=date(1997,1,1)
    for row in rows:
        stamp,i,n,price,days=row
        start=date.fromisoformat(stamp)
        if not (last<=start<=a.season.today and all(type(v)==int for v in row[1:])
                and 0<=i<9 and 1<=n<=99 and 0<price<=100000000 and 1<=days<=365):
            raise ValueError('Ordine non valido')
        last=start+timedelta(days=n*days)
        if last.year!=start.year:raise ValueError('Consegna fuori stagione')
        a.orders.append(row)

def pending(a,i):
    due=a.design_due.get(str(i))
    if due and date.fromisoformat(due)>a.season.today:return date.fromisoformat(due)

def origin_axes(a,i):
    u=latest(a,i)
    return offsets(a.lot_axes[u.lotto]) if u else [0,0]

def offsets(axes):
    return axes if len(axes)==2 else [max(0,v-96) for v in axes[:2]]

def design_quote(a,i,points=None):
    head=a.engineers.heads[0]
    if head is None:return 0,0
    x,y=a.draft[i] if points is None else (points,0)
    return native.design_quote(a.tables,SLOTS[i],a.engineers.people[head].rating,
                               a.facilities[0],[r[0] for r in a.crew[:5]],x,y,points is not None)

def design_days(a,i):
    return design_quote(a,i)[0]

def begin_design(a,i,design,proposal=None):
    days,cost=design_quote(a,i,proposal[2] if proposal else None)
    if pending(a,i) or not days or days>(date.max-a.season.today).days:return False
    if cost>a.cash.balance:return False
    if proposal:
        axes=proposal[0]
    else:
        u=latest(a,i)
        axes=a.lot_axes[u.lotto].copy() if u else [0,0]
        for j,d in enumerate(a.draft[i]):axes[j]+=d
        if max(axes)>(64 if len(axes)==2 else 160):return False
    a.cash.drawings.append([a.season.today.isoformat(),cost])
    a.design_axes[i]=axes
    a.draft[i]=[0,0]
    a.designs[i]=design
    a.design_due[str(i)]=(a.season.today+timedelta(days=days)).isoformat()
    return True

def reason(a):
    due=pending(a,a.part)
    if due:return f'Disegno fino al {due:%d/%m}'
    n=a.production[a.part]
    price,days,quality=quote(a)
    if active(a):return 'Linea occupata'
    if sum(r[2] for r in a.orders)+n>65535:return 'Limite matricole raggiunto'
    if n>9:return 'Massimo 9 pezzi'
    if not n:return 'Imposta i pezzi'
    if not breakdown(a,price,quality)[5]:return 'Fondi insufficienti'
    if (a.season.today+timedelta(days=n*days)).year!=a.season.today.year:return 'Oltre fine stagione'
    return ''

def action(a,cmd):
    if cmd=='order' and not reason(a):a.confirm_order=True
    elif cmd=='order_yes' and a.confirm_order and not reason(a):
        i=a.part
        price,days,quality=quote(a)
        _,fee,gross,credit,_,_=breakdown(a,price,quality)
        stamp=a.season.today.isoformat()
        qty=a.production[i]
        a.cash.supplies.append([stamp,12,gross,gross-credit,len(a.orders)])
        a.cash.fees.append([stamp,fee])
        a.orders.append([stamp,i,qty,price,days])
        a.lots.append(a.dimensions[i].copy())
        a.lot_axes.append(a.design_axes[i].copy())
        a.specs.append([a.material,a.resources,quality,a.designs[i].copy()])
        a.production[i]=0
        a.confirm_order=False
        try:a.store()
        except Exception:
            for rows in (a.cash.supplies,a.cash.fees,a.orders,a.lots,a.lot_axes,a.specs):rows.pop()
            a.production[i]=qty
            a.confirm_order=True
            raise
    else:a.confirm_order=False

def draw(skin,a,W,H):
    u=min(W/800,H/468)
    def xy(x,y):return round(W/2+(x-400)*u),round(H/2+(y-234)*u)
    def box(x,y,r,b):return (*xy(x,y),*xy(r,b))
    out=Image.new('RGB',(W,H),'#111214')
    src=skin.pcx[15]
    def tile(srcbox,dest):
        x,y,r,b=box(*dest)
        out.paste(src.crop(srcbox).resize((r-x,b-y),Image.Resampling.LANCZOS),(x,y))
    tile((0,0,640,468),(0,0,800,468))
    if xy(0,0)[0]>0:
        edge=xy(0,0)[0]
        out.paste(out.crop((edge,0,edge+1,H)).resize((edge,H)),(0,0))
        out.paste(out.crop((W-edge-2,0,W-edge-1,H)).resize((edge+1,H)),(W-edge-1,0))
    tile((36,28,359,63),(45,28,368,63))
    tile((359,28,489,63),(368,28,611,63))
    d=ImageDraw.Draw(out)
    gold='#ffcf65'
    def txt(x,y,t,size=10,color='white',anchor='lm',width=210):
        f=max(6,round(size*u))
        while f>6 and face(f).getlength(t)>width*u:f-=1
        d.text(xy(x,y),t,font=face(f),fill=color,anchor=anchor,stroke_width=max(1,round(u*.4)),stroke_fill='black')
    def btn(x,y,w,h,t,op,n=0,on=False):
        region=box(x,y,x+w,y+h)
        d.rounded_rectangle(region,round(5*u),fill='#76441b' if on else '#424746',outline='#a8aaa4',width=max(1,round(u)))
        txt(x+w/2,y+h/2,t,10,gold if on else 'white','mm',w-5)
        a.buttons.append((*region,(op,n)))
    def panel(x,y,r,b):
        d.rectangle(box(x,y,r,b),fill='#171a1c',outline='#555956')
    i=a.part
    n=a.production[i]
    price,days,quality=quote(a)
    work,fee,gross,credit,total,_=breakdown(a,price,quality)
    job=active(a)
    txt(677,45,a.season.today.strftime('%d.%m.%Y'),11,'white','mm')
    txt(81,74,PARTS[i].upper(),10)
    txt(452,74,'Scorta   '+str(stock(a)[i]),10,gold,'rm')
    panel(87,87,452,151)
    for k,name in enumerate(PARTS):
        btn(91+120*(k%3),89+20*(k//3),116,19,name,'part',k,k==i)
    btn(99,158,31,24,'+','quantity',1)
    btn(135,158,25,24,'−','quantity',-1)
    txt(190,170,str(n),12,'white','mm')
    txt(226,170,'Pezzi')
    btn(318,157,137,26,reason(a) or 'Inizio','order',on=not reason(a))
    panel(479,70,733,183)
    txt(489,82,'Materiale',9)
    for k in range(1,6):btn(552+34*(k-1),73,30,18,str(k),'material',k,k<=a.material)
    txt(489,104,'Risorse',9)
    btn(550,95,24,18,'−','resources',-1)
    btn(701,95,24,18,'+','resources',1)
    d.rectangle(box(576,99,699,109),fill='#393e40')
    d.rectangle(box(576,99,576+123*a.resources/75,109),fill=gold)
    for k in range(76):
        a.buttons.append((*box(576+123*k/76,95,576+123*(k+1)/76,113),('set_resources',k)))
    txt(489,125,'Qualità stimata',9)
    txt(721,125,'★'*quality+'☆'*(5-quality),11,gold,'rm')
    for j,(label,val) in enumerate([('Pezzo   /   '+str(days)+' gg',money(price)),('Totale   /   '+str(days*n)+' gg',money(total))]):
        y=147+j*20
        txt(491,y,label,9)
        txt(720,y,val,10,gold if j==1 else 'white','rm')
    # Mantiene le proporzioni della monoposto.
    panel(67,205,373,308)
    tile((54,206,297,306),(99,206,342,306))
    txt(438,236,'Nuovo',10,'white','mm')
    txt(438,248,'ordine',10,'white','mm')
    txt(438,274,'In produzione',9,'white','mm')
    panel(504,201,739,309)
    txt(516,218,provenance(a.designs[i]),10,gold)
    who=a.finance.staff[a.team][1][2]
    btn(515,233,212,25,who or 'Posto vacante','engineers',1)
    btn(515,269,212,27,'Magazzino   /   '+str(sum(stock(a)))+' pezzi','inventory')
    panel(87,316,733,377)
    if job:
        stamp,k,count,cost,span=job
        done=sum(u.presente or u.id in a.scrapped for u in warehouse(a) if u.lotto==len(a.orders)-1)
        start=date.fromisoformat(stamp)
        spec=a.specs[-1]
        txt(100,332,PARTS[k],12,gold)
        txt(100,369,provenance(spec[3])+'   •   Materiale '+str(spec[0])+'   •   Qualità '+str(spec[2]) if spec else 'Origine ignota',9)
        txt(312,332,f'Consegnati   {done} / {count}')
        txt(718,332,'Fine   '+(start+timedelta(days=count*span)).strftime('%d.%m.%Y'),10,'white','rm')
        d.rectangle(box(101,350,717,362),fill='black')
        frac=(a.season.today-start).days/(count*span)
        if frac:d.rectangle(box(101,350,101+616*frac,362),fill='#eb9f40')
    else:
        txt(103,337,'Linea disponibile',12,gold)
        txt(103,360,'Scegli un componente e la quantità. Inizio apre il riepilogo prima del pagamento.',10,width=610)
    txt(66,404,'Cassa   '+money(a.cash.balance),11,gold)
    btn(468,394,134,24,'annulla','department',0)
    btn(607,394,133,24,'OK','office')
    for j,(label,cmd,nr) in enumerate([('Ufficio','office',0),('Design','department',2),('Fabbrica','department',0),('Tunnel','department',3),('Vetture','department',4),('Magazzino','inventory',0),('Calendario','calendar',0)]):
        btn(3+114*j,440,110,24,label,cmd,nr)
    if a.confirm_order or a.inventory:
        a.buttons=[]
        panel(175,106,625,372)
        if a.inventory:
            txt(200,132,'MAGAZZINO',15,gold)
            txt(591,132,'Ultimo disponibile   /   Liberi',10,gold,'rm')
            for k,c in enumerate(stock(a)):
                txt(202,160+21*k,PARTS[k],11)
                spec=None
                if c:
                    unit=available(a,k)[-1]
                    spec=a.specs[unit.lotto]
                    label=provenance(spec[3])+'   Q'+str(unit.qualita) if spec else 'Origine ignota'
                    txt(346,160+21*k,f'#{unit.id:03d}   {label}',9,width=212)
                txt(591,160+21*k,str(c),11,'white','rm')
            btn(202,334,190,26,'Condizioni e riparazioni','service')
            btn(400,334,195,26,'Indietro','dismiss')
            if a.service_page is not None:
                import sinistri
                a.buttons=[]
                sinistri.draw_service(a,panel,txt,btn)
        else:
            txt(203,140,'NUOVO ORDINE',16,gold)
            name,stars=supplier(a)
            delivery=(a.season.today+timedelta(days=days*n)).strftime('%d.%m.%Y')
            txt(204,164,f'{n} × {PARTS[i]}     •     Consegna {delivery}',11,width=390)
            for j,(label,value) in enumerate([('Lavorazione',work),('Gestione',fee),
                    (f'Materiali   /   qualità {quality} su 5',gross),(name+'   '+'★'*stars,-credit),
                    ('Addebito immediato',total)]):
                col=gold if j==4 else 'white'
                txt(204,190+22*j,label,11,col,width=235)
                txt(592,190+22*j,money(value),11,col,'rm',145)
            txt(204,302,'Dopo la conferma non puoi annullare la lavorazione.',10,width=390)
            btn(200,323,181,31,'Annulla','dismiss')
            btn(418,323,181,31,'Conferma','order_yes',on=True)
    return out
