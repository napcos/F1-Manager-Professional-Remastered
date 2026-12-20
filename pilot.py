"""Scheda pilota e accesso alle trattative del 1998."""
from economy import money

def action(a,cmd,n):
    if cmd=='pilot':
        a.seat=n
        a.person=a.pair[n]
        a.screen='pilot'
    elif cmd=='browse_driver':
        a.person=(a.person+n)%len(a.drivers)
        if a.person in a.pair:a.seat=a.pair.index(a.person)
    elif cmd=='seat' and a.person not in a.pair:a.seat=n
    elif cmd=='manage':a.screen='drivers'
    elif cmd=='negotiate':
        old=a.pair[a.seat]
        if a.person==old and old not in a.market.live:
            a.contracts.open(a,a.seat)
        elif old in a.market.live:
            a.market.open(a,a.seat)
        elif old not in a.contracts.signed and not a.market.taken(a.person):
            a.market.open(a,a.seat)
            a.market.select(a,a.person)

def draw(a,btn,txt,d,rect,out):
    i=a.person
    p=a.eco.drivers[i]
    own=i in a.pair
    team=a.team if own else a.market.owners.get(i)
    gold='#ffbd51'
    a.skin.panel(out,rect(60,185,1320,568))
    for j in range(32):
        for k in range(2):
            d.rectangle(rect(410+19*j,205+19*k,19,19),fill=('#515354','#303134')[(j+k)%2])
    txt(92,225,'SQUADRA   /   STATO',23,gold)
    txt(1340,225,a.season.today.strftime('%d.%m.%Y'),23,anchor='rm')
    a.skin.portrait(out,i,rect(95,264,180,180))
    age=a.ages[i]
    txt(310,292,f'{a.drivers[i]}   •   {age} anni',29,width=415)
    txt(310,350,a.teams[team] if team is not None else 'Libero',25,gold,410)
    txt(310,406,'Titolare '+str(a.seat+1) if own else 'Altra scuderia' if team is not None else 'Senza contratto',21)
    for k,(key,val) in enumerate([('Stipendio annuo',p.annual),('Premio per punto',p.point),('Premio mondiale',p.world)]):
        txt(765,289+56*k,key,21)
        txt(1338,289+56*k,money(val),23,gold,255,'rm')
    for j,(key,value) in enumerate([('Esperienza',p.experience),('Intelligenza',p.intelligence),('Talento',p.talent),('Concentrazione',p.focus),('Motivazione',p.motivation),('Forma',p.form),('Aggressività',p.aggression)]):
        x=95+(j%2)*650
        y=491+40*(j//2)
        txt(x,y,key,19)
        d.rectangle(rect(x+235,y-8,292,16),fill='#151319',outline='#92918b')
        if value:d.rectangle(rect(x+237,y-6,288*min(value,100)/100,12),fill='#ec852d')
        txt(x+588,y,str(value),19,anchor='rm')
    btn(92,665,98,57,'‹','browse_driver',-1)
    txt(276,694,f'{i+1} / {len(a.drivers)}',22,anchor='mm')
    btn(363,665,98,57,'›','browse_driver',1)
    if not own:
        for k in range(2):btn(495+202*k,665,189,57,'Sedile '+str(k+1),'seat',k,a.seat==k)
    old=a.pair[a.seat]
    if old in a.market.live:label='Offerta in corso'
    elif own:label='Rinnovo firmato' if old in a.contracts.signed else 'Negoziato'
    elif old in a.contracts.signed or a.market.taken(i):
        txt(1150,693,'Trattativa non disponibile',20,gold,380,'mm')
        return
    else:label='Negoziato'
    btn(940,665,400,57,label,'negotiate',active=True)
