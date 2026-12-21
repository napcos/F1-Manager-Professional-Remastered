"""Sede della scuderia. Il registro conserva le conferme anche oltre dicembre."""
from datetime import date,timedelta
from messages import Notice
from economy import money
import native

NAMES=('Progettazione','Produzione','Aerodinamica','Assemblaggio','Trasporto')
SHORT=('Libero','Design','Fabbrica','Galleria','Montaggio','Trasporto')

def restore(a,records):
    if type(records)!=list or len(records)>24:raise ValueError('Cantieri')
    a.builds=records
    a.site_slot=1
    a.site_kind=2
    a.site_confirm=False
    a.site_note=''
    sync(a)
    a.site_slot=next((i for i,(kind,_) in enumerate(a.plots,1) if not kind),1)

def sync(a):
    today=a.season.today
    jobs=[]
    for stamp,slot,kind in a.builds:
        if type(slot)!=int or type(kind)!=int or not 1<=slot<=24 or not 1<=kind<=5:
            raise ValueError('Lotto non valido')
        start=date.fromisoformat(stamp)
        if not date(1997,1,1)<=start<=today or stamp!=start.isoformat():raise ValueError('Data cantiere')
        jobs.append(((today-start).days,slot,kind))
    a.plots,a.facilities,a.site_limits,a.build_quotes=native.facilities(a.source_laps,a.team,a.tables,a.seed,jobs)
    a.finance.workforce[a.team][0]=a.facilities[1]
    a.finance.department_data[a.team][0]=a.facilities[3]
    a.mail.items=[e for e in a.mail.items if not e.key.startswith('site-')]
    for stamp,slot,kind in a.builds:
        finish=date.fromisoformat(stamp)+timedelta(days=a.build_quotes[slot-1][kind-1][1])
        if finish.year==today.year:
            a.mail.items.append(Notice(finish,f'site-{slot}','Lavori conclusi','Direzione tecnica',
                (NAMES[kind-1],f'La struttura sul lotto {slot} è operativa.',f'Consegna del {finish:%d.%m.%Y}')))
    a.mail.items.sort(key=lambda e:e.day)

def available(a):
    price,days=a.build_quotes[a.site_slot-1][a.site_kind-1]
    if a.plots[a.site_slot-1][0]:return 'Lotto occupato'
    if a.facilities[a.site_kind-1]>=a.site_limits[a.site_kind-1]:return 'Limite di strutture raggiunto'
    if a.cash.balance<price:return 'Fondi insufficienti'
    if (date.max-a.season.today).days<days:return 'Data di consegna non valida'
    return ''

def action(a,cmd,n):
    a.site_note=''
    if cmd=='site_slot' and 1<=n<=24:a.site_slot=n
    elif cmd=='site_kind' and 1<=n<=5:a.site_kind=n
    elif cmd=='site_order':
        a.site_confirm=not available(a)
        return
    elif cmd=='site_yes' and a.site_confirm and not available(a):
        stamp=a.season.today.isoformat()
        a.builds.append([stamp,a.site_slot,a.site_kind])
        a.site_confirm=False
        try:
            sync(a)
            a.store()
        except Exception:
            a.builds.pop()
            sync(a)
            raise
        a.site_note='Lavori avviati'
    a.site_confirm=False

def draw(a,text,btn,gold,panel):
    text(75,148,f'SEDE   /   {a.season.today:%d.%m.%Y}',23,gold)
    text(829,148,'Cassa   '+money(a.cash.balance),22,'white','rm')
    for j,(kind,days) in enumerate(a.plots):
        x,y=70+193*(j%4),183+76*(j//4)
        label=f'{j+1:02}  '+(f'{days} gg' if days else SHORT[kind])
        btn(x,y,182,60,label,'site_slot',j+1,j+1==a.site_slot)
    panel(862,131,504,535)
    slot=a.site_slot
    kind,left=a.plots[slot-1]
    text(888,167,f'LOTTO {slot:02}   /   '+(NAMES[kind-1] if kind else 'Libero'),23,gold)
    for i,name in enumerate(NAMES,1):
        label=f'{name}   •   {a.facilities[i-1]}/{a.site_limits[i-1]} in servizio'
        if kind:text(890,223+52*(i-1),label,20,gold if kind==i else 'white')
        else:btn(887,201+52*(i-1),453,44,label,'site_kind',i,i==a.site_kind)
    price,days=a.build_quotes[a.site_slot-1][a.site_kind-1]
    if kind:
        text(889,501,'In costruzione' if left else 'In servizio',22,gold)
        if left:text(889,546,f'Consegna   {a.season.today+timedelta(days=left):%d.%m.%Y}   •   {left} gg',20)
        text(889,607,a.site_note or 'Scegli un lotto libero per costruire.',19,width=442)
    else:
        text(889,491,money(price)+f'   •   {days} giorni',23,gold)
        reason=available(a)
        if reason:text(889,552,reason,22)
        else:
            text(889,535,f'Consegna   {a.season.today+timedelta(days=days):%d.%m.%Y}',20)
            if a.site_confirm:
                btn(887,581,212,51,'Annulla','site_cancel')
                btn(1112,581,228,51,'Conferma','site_yes',0,True)
            else:btn(887,581,453,51,'Costruisci','site_order')
    note='Addebito alla conferma. La struttura entra in servizio alla consegna.'
    if not kind and not available(a):
        dep=a.site_kind-1
        future=1+sum(t==a.site_kind for t,_ in a.plots)
        if dep<4:
            lo,hi=native.staff_range(a.site_kind,future)
            crew=a.finance.staff[a.team][dep][0]
            note=f'Meccanici attuali  {crew}    •    Fascia consigliata a lavori conclusi  {lo}–{hi}'
        else:note=f'Capacità di trasporto a lavori conclusi   {future*a.volumes[0]}'
    text(75,657,note,18,width=767)
