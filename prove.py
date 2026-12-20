"""Simulazione isolata, senza addebiti o avanzamento del calendario."""
import native
from production import warehouse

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
        values.append(score)
    return values

def action(a,cmd,n):
    if cmd=='test_gp':a.test_gp=(a.test_gp+n)%17
    elif cmd=='test_car':a.test_car=1-a.test_car
    elif cmd=='test_run':
        args=(a.lap_data,a.team,a.pair[a.test_car],a.test_gp)
        setup=a.setups.get(key(a),BASE)
        try:
            result=native.laps(*args,setup,parts(a))
            stock=native.laps(*args,setup,[0]*9)
        except ValueError:
            a.test_result=False
            return
        prev=a.test_reference.get(key(a))
        a.test_result=(result,stock,prev)
        a.test_reference[key(a)]=result[0]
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
    btn(786,131,580,49,f'Vettura {a.test_car+1}   /   '+a.drivers[a.pair[a.test_car]]+'    ›','test_car')
    x,y,s,t,c,w=a.setups.get(key(a),BASE)
    labels=('Ala anteriore','Ala posteriore','Sospensioni','Gomme','Stato iniziale','Pista')
    vals=(f'{x}°',f'{y}°',str(s),'Pioggia' if t==5 else f'Slick {t}',f'{c}%','Bagnata' if w else 'Asciutta')
    for i,(name,val) in enumerate(zip(labels,vals)):
        top=211+60*i
        text(94,top+22,name,23)
        btn(385,top,70,44,'−','test_setting',2*i)
        text(561,top+22,val,23,gold,'mm')
        btn(666,top,70,44,'+','test_setting',2*i+1)
    btn(82,597,254,51,'Ripristina assetto','test_reset')
    btn(353,597,384,51,'Simula 3 giri','test_run',0,True)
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
        text(1076,370,'Seleziona Simula 3 giri' if a.test_result is None else 'Prova non riuscita',24,'white','mm')
    text(813,589,'Assetto salvato per circuito e vettura.',18,gold)
    text(813,621,'Stima senza costi, usura permanente o cambio data.',17,width=520)
