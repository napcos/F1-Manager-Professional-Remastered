"""Organico per reparto e qualifica. Le modifiche restano in bozza fino a OK."""
import random
import native
from economy import money
from engineers import DEPTS

# Ciascuna riga contiene organico, salario, premio, mercato di riferimento e residuo.
RANGES=((300,500),(200,400),(100,250),(50,110),(20,50))

def restore(a,state):
    f=a.finance
    a.crew_edit=None
    a.morale=native.departments(f.department_data[a.team][1:])
    sync_morale(a)
    a.crew_changed=state is not None
    today=a.season.today
    month=12*(today.year-1997)+today.month-1
    a.crew_month=0 if state is None else state['month']
    if type(a.crew_month)!=int or not 0<=a.crew_month<=month:raise ValueError('Mese mercato')
    if state is not None:state=state['rows']
    if state is None:
        rng=random.Random(a.seed)
        state=[]
        for j in range(25):
            size=rng.randint(*RANGES[j%5])
            state.append([*f.grades[25*a.team+j][:3],size,size])
    if not isinstance(state,list) or len(state)!=25:raise ValueError('Reparti meccanici')
    for j,row in enumerate(state):
        if not isinstance(row,list) or len(row)!=5 or any(type(x)!=int or x<0 for x in row):
            raise ValueError('Organico meccanici')
        n,s,b,start,left=row
        lo,hi=RANGES[j%5]
        if not lo<=start<=2147483647 or left>500 or max(s,b)>1000000 or n>500*(month+1)+f.grades[25*a.team+j][0]:
            raise ValueError('Dati mercato meccanici')
    a.crew=state
    refresh(a)

def refresh(a):
    # F1.EXE 34934 e C678A. Una variazione per ogni mese attraversato.
    day=a.season.today
    month=12*(day.year-1997)+day.month-1
    while a.crew_month<month:
        a.crew_month+=1
        rng=random.Random((a.seed<<32)+a.crew_month)
        for j,row in enumerate(a.crew):
            lo,hi=RANGES[j%5]
            row[3]=row[4]=min(hi,max(lo,row[4]*rng.randint(50,150)//100))

def sync(a):
    f=a.finance
    for d in range(5):
        rows=a.crew[5*d:5*d+5]
        count=sum(r[0] for r in rows)
        cost=sum(r[0]*r[1] for r in rows)
        f.staff[a.team][d]=(count,cost,*f.staff[a.team][d][2:])
        f.mechanic_rates[5*a.team+d]=sum(r[0]*r[2] for r in rows)
    f.workforce[a.team][3:]=[r[0] for r in a.crew[5:10]]

def select(a,j):
    refresh(a)
    _,salary,bonus,*_=a.crew[j]
    a.crew_edit=[j,(salary+99)//100*100,(bonus+99)//100*100,0]

def interested(a,j,salary):
    return interested_preview(a,j,salary,*a.crew[j][3:])

def interested_preview(a,j,salary,start,left):
    f=a.finance
    level=f.crew_levels[f.levels[a.team]]
    return native.interested_mechanics(j%5+1,level,salary,f.grades[25*a.team+j][3],start,left)

def preview(a):
    j,wage,bonus,delta=a.crew_edit
    count,old,rate,start,left=a.crew[j]
    return [count+delta,native.mechanic_average(count,old,delta,wage),
            native.mechanic_average(count,rate,delta,bonus),start+max(0,-delta),min(500,left-delta)]

def action(a,cmd,n):
    if cmd=='crew_morale':a.crew_edit='morale';return
    if cmd=='crew_cancel':a.crew_edit=None;return
    if cmd=='crew_open' and 0<=n<5:return select(a,5*n)
    if not isinstance(a.crew_edit,list):return
    j,wage,bonus,delta=a.crew_edit
    if cmd=='crew_grade' and 0<=n<5:select(a,j//5*5+n)
    elif cmd=='crew_step' and abs(n) in (1,2,3):
        k=abs(n)
        if k==3:delta+=1 if n>0 else -1
        else:
            amount=(1000 if k==1 else 100)*(1 if n>0 else -1)
            a.crew_edit[k]=min(1000000,max(0,a.crew_edit[k]+amount))
        a.crew_edit[3]=max(-a.crew[j][0],min(delta,interested(a,j,a.crew_edit[1])))
    elif cmd=='crew_ok':
        if delta:
            a.crew[j]=preview(a)
            a.crew_changed=True
            sync(a)
            a.store()
        a.crew_edit=None

def draw(a,btn,txt,box):
    if a.crew_edit=='morale':return draw_morale(a,btn,txt,box)
    j,wage,bonus,delta=a.crew_edit
    d,rank=divmod(j,5)
    gold='#ffcb62'
    for k,name in enumerate(DEPTS):
        btn(62+265*k,245,253,42,name,'crew_open',k,k==d,18)
    box(62,296,1314,315)
    for x,label in zip((86,310,480,692,862,1120),('Qualifica','Mercato','Interessati','Organico','Salario medio','Premio/punto')):
        txt(x,320,label,18,gold)
    rows=a.crew[d*5:d*5+5]
    rows[rank]=preview(a)
    for k,(count,pay,rate,start,left) in enumerate(rows):
        y=365+46*k
        btn(79,y-20,188,40,str(k+1)+' stelle' if k else '1 stella','crew_grade',k,k==rank,18)
        interest=interested(a,d*5+k,wage if k==rank else pay)
        if k==rank:interest=interested_preview(a,j,wage,start,left)
        for x,v in zip((310,480,692,862,1120),(left,interest,count,money(pay),money(rate))):
            txt(x,y,str(v),19,gold if k==rank else 'white',225)
    total=sum(r[0] for r in rows)
    average=sum((k+1)*r[0] for k,r in enumerate(rows))/max(1,total)
    cost=sum(r[0]*r[1] for r in rows)
    info=f'{total} addetti   •   Qualità {average:.2f}/5   •   {money(cost//12)} al mese'
    if d==4:info+=f'   •   Box +{native.pit_delay(a.engineers.pit_staff(a)[0],total)/100:.2f} s'
    txt(85,586,info,19,'#ff8366' if d==4 and total<16 else gold,1250)
    for k,(name,v) in enumerate((('Stipendio annuo',money(wage)),('Premio per punto',money(bonus)),
                                 ('Licenziamenti' if delta<0 else 'Assunzioni',str(abs(delta)))),1):
        x=65+333*(k-1)
        txt(x+155,642,name,18,gold,300,'mm')
        btn(x,665,60,48,'−','crew_step',-k)
        txt(x+155,689,v,18,'white',182,'mm')
        btn(x+250,665,60,48,'+','crew_step',k)
    btn(1070,627,300,46,'Annulla','crew_cancel')
    btn(1070,685,300,46,'OK','crew_ok',active=True)

def after_gp(a,gp,w):
    order={row[0]:pos for pos,row in enumerate(w['sessions'][2],1)}
    retirements=w.get('retired',{})
    results=[]
    for row in w['rows'][:2]:
        i=row[1]
        results.extend([order.get(i,0),int(str(i) in retirements)])
    heads=[]
    for i in a.engineers.heads:
        heads.extend([0,0] if i is None else [a.engineers.people[i].rating,a.finance.head_traits[i]])
    a.morale=native.departments(a.morale,a.seed+gp+a.season.today.year*65537,
                                results,a.finance.crew_levels,heads)
    sync_morale(a)

def sync_morale(a):
    a.finance.workforce[a.team][1:3]=a.morale[3:5]

def draw_morale(a,btn,txt,box):
    box(62,254,1314,420)
    gold='#ffcb62'
    for x,label in zip((86,330,729,954,1202),('Reparto','Responsabile','Motivazione','Soddisfazione','Pressione')):
        txt(x,293,label,19,gold)
    for k,name in enumerate(DEPTS):
        y=353+65*k
        txt(86,y,name,19)
        btn(320,y-23,356,46,a.finance.staff[a.team][k][2] or 'Posto vacante','engineers',k,False,18)
        m,s,p=a.morale[3*k:3*k+3]
        txt(790,y,f'{m}%',20,anchor='mm')
        txt(1020,y,f'{s}%',20,anchor='mm')
        txt(1250,y,f'{p}/57',20,anchor='mm')
    btn(62,702,348,51,'Organico','crew_cancel')
    txt(450,726,'Seleziona un responsabile per aprire la sua scheda.',19,gold,875)
