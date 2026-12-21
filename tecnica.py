"""Regolamento e sviluppo mensile delle scuderie con profilo sul CD."""
import native
from production import PARTS,warehouse

def update(a):
    s=a.season.today
    from cash import next_month
    a.cycles=next_month(s)-1
    if len(a.tech_months)>a.cycles:raise ValueError('Mesi di sviluppo futuri')
    while len(a.tech_months)<a.cycles:a.tech_months.append(a.finance.levels[:12])
    a.rules,a.proposal,a.rivals=native.technical(a.tables,a.seed,a.cycles,a.team,
        a.finance.levels,s.year-1997,a.tech_history,a.tech_months,a.tech_impact,a.tech_work)

def valid(size,limits):
    return type(size)==list and len(size)==3 and all(type(v)==int and 0<v<=m for v,m in zip(size,limits))

def restore(a,settings):
    a.seed=settings.get('seed',1997)
    if type(a.seed)!=int or not 0<=a.seed<2**32:raise ValueError('Seme tecnico non valido')
    a.tech_history=[]
    for report in a.history:
        if 'tech_months' in report:a.tech_history.append(report['tech_months'])
        elif a.tech_history:raise ValueError('Archivio tecnico incompleto')
    a.tech_months=settings.get('tech_months',[])
    if type(a.tech_months)!=list:raise ValueError('Registro tecnico')
    a.tech_impact=[]
    a.tech_work=[]
    a.rival_detail=None
    update(a)
    caps=a.rules[1]
    a.dimensions=settings.get('dimensions',[row.copy() for row in caps])
    if type(a.dimensions)!=list or len(a.dimensions)!=9 or not all(map(valid,a.dimensions,caps)):
        raise ValueError('Misure del progetto non valide')
    a.lots=settings.get('lots',[])
    if type(a.lots)!=list or len(a.lots)>len(a.orders):raise ValueError('Lotti non validi')
    a.lots.extend([None]*(len(a.orders)-len(a.lots)))
    for dims,order in zip(a.lots,a.orders):
        if dims is not None and not valid(dims,caps[order[1]] if order[0][:4]==str(a.season.today.year) else [2147483647]*3):raise ValueError('Misure lotto non valide')

def mounted(a,i):
    uid=a.fitted[a.vehicle][i]
    if not uid:return 'Serie'
    size=a.lots[warehouse(a)[uid-1].lotto]
    if size is None:return 'N/D'
    year=a.season.today.year%100
    if not valid(size,a.rules[1][i]):return f'Fuori {year:02}'
    return f'OK {year:02} + {(year+1)%100:02}' if valid(size,a.proposal[1][i]) else f'Solo {year:02}'

def draw(a,text,btn,gold):
    text(70,143,f'MASSA MINIMA   {a.season.today.year}   {a.rules[0]:g} kg     /     PROPOSTA {a.season.today.year+1}   {a.proposal[0]:g} kg',20,gold)
    btn(780,121,218,43,('Vettura 1','Vettura 2','Muletto')[a.vehicle],'vehicle',(a.vehicle+1)%3)
    for x,label in [(70,'COMPONENTE'),(310,f'LIMITI {a.season.today.year}'),(550,f'PROPOSTA {a.season.today.year+1}'),(812,'MONTATO')]:
        text(x,194,label,18,gold)
    for i,name in enumerate(PARTS):
        y=215+39*i
        btn(64,y,221,35,name,'part',i,i==a.part)
        for x,caps in [(310,a.rules[1]),(550,a.proposal[1])]:
            text(x,y+17,' × '.join(map(str,caps[i])),18,gold if caps[i]!=a.rules[1][i] else 'white')
        status=mounted(a,i)
        text(812,y+17,status,18,'#ff987b' if status.startswith(('Solo','Fuori')) else 'white')
    text(70,592,'NUOVI LOTTI   /   '+PARTS[a.part].upper(),18,gold)
    btn(666,574,315,38,'Adatta ai due regolamenti','adapt')
    for j,label in enumerate(('Lunghezza','Larghezza','Altezza')):
        x=68+310*j
        text(x,643,label,17)
        btn(x+109,622,44,40,'−','measure',2*j)
        text(x+192,642,str(a.dimensions[a.part][j]),19,gold,'mm')
        btn(x+232,622,44,40,'+','measure',2*j+1)
    if a.rival_detail is not None:
        draw_rival(a,text,btn,gold,a.rival_detail)
        return
    text(1015,145,f'RIVALI   /   MESI CHIUSI   {a.cycles}',19,gold)
    for x,label in [(1015,'Team'),(1165,'kg'),(1228,'Carico'),(1310,'Resist.')]:text(x,192,label,16,gold)
    y=231
    for i,(mass,down,drag,_) in enumerate(a.rivals[:12]):
        if i==a.team:continue
        change=a.tech_impact[i]
        btn(1007,y-14,121,28,a.teams[i],'rival_detail',i)
        if change:text(1131,y,'!!' if change<0 else '!',17,'#ff987b' if change<0 else gold)
        for x,v in [(1165,mass),(1228,down),(1310,drag)]:text(x,y,f'{v:.1f}',16)
        y+=30
    if a.tech_history:text(1015,580,'Nuove norme    ! impatto ordinario    !! forte',15,gold,width=350)
    mass,down,drag,_=a.rivals[a.team]
    text(1015,615,'TUA VETTURA DI SERIE',16,gold)
    text(1015,647,f'{mass:.1f} kg    •    Carico {down:.1f}    •    Resist. {drag:.1f}',16,width=348)


def monthly_staff(a,i):
    return (native.payroll(a.eco.drivers[j].annual for j in a.pairs[i]),
            a.finance.engineer_pay(i),native.payroll(r[1] for r in a.finance.staff[i]))

def draw_rival(a,text,btn,gold,i):
    from economy import money
    text(1015,145,a.teams[i].upper(),21,gold,width=350)
    text(1015,188,'STIPENDI MENSILI',17,gold)
    pay=monthly_staff(a,i)
    for j,(label,cost) in enumerate(zip(('Piloti titolari','Ingegneri','Meccanici','Totale'),(*pay,sum(pay)))):
        y=219+27*j
        text(1015,y,label,17)
        text(1360,y,money(cost),17,gold if j==3 else 'white','rm',176)
    text(1015,344,f'SVILUPPO   /   {a.cycles} MESI CHIUSI',17,gold)
    start,added,spent,left,weight,down,risk,drag,unused=a.tech_work[i]
    for j,(label,v) in enumerate((('Punti iniziali',start),('Reintegri',added),('Punti impegnati',spent),
            ('Peso / carico',f'{weight} / {down}'),('Rischio / resistenza',f'{risk} / {drag}'),
            ('Quota non utilizzata',unused),('Punti disponibili',left))):
        y=375+30*j
        text(1015,y,label,17)
        text(1360,y,str(v),17,gold if j in (2,6) else 'white','rm',105)
    btn(1010,600,350,48,'Torna alle scuderie','rival_detail',-1)
