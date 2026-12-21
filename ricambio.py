"""Evoluzione piloti. Le matricole restano fisse, le identità storiche no."""
from dataclasses import replace
from datetime import date
import struct
import native
from economy import Driver
from messages import Notice

START=64+5100+33240
def seed(a,i,y):
    return (a.seed ^ (i+1)*2654435761 ^ y*2246822519)&0xffffffff

def restore(a,state):
    a.rookies=state.get('rookies',{})
    a.retiring=set(state.get('retiring',state.get('pending_retirements',[])))
    if not all(type(i)==int and 0<=i<59 for i in a.retiring):raise ValueError('Ritiri')
    a.debuts=state.get('debuts',[])
    a.drivers=a.pages[1].copy()
    a.skin.faces=a.skin.pool[:59]
    a.base_laps=a.source_laps
    a.lap_data=a.base_laps
    a.birth=[]
    for i in range(59):
        pos=START+i*568
        age=struct.unpack_from('<I',a.source_laps,pos+112)[0]
        month=struct.unpack_from('<I',a.source_laps,pos+508)[0]
        a.birth.append((1997,age,month,a.original_drivers[i].focus))
    for k,(year,key) in a.rookies.items():
        i=int(k)
        if not 0<=i<59 or not 1997<=year<=a.season.today.year:raise ValueError('Esordiente')
        first,last,age,month,weight,pay,exp,intel,talent,focus,mot,form,agg,*_=native.life(key,mode=2)
        a.drivers[i]=a.finance.names[first]+' '+a.finance.names[71+last]
        a.skin.faces[i]=a.skin.pool[56+last]
        a.birth[i]=(year,age,month,focus)
        if k in a.pay:pay,point,world=a.pay[k]
        else:point=world=0
        a.eco.drivers[i]=Driver(pay,point,world,exp,intel,talent,focus,mot,form,agg)
    evolve(a)

def evolve(a):
    day=a.season.today
    data=bytearray(a.source_laps)
    a.ages=[]
    for i,(start,age,month,focus) in enumerate(a.birth):
        for y in range(start,day.year+1):
            if (y==start and (month==1 or (str(i) in a.rookies and month<=9))) or (y==day.year and month>day.month):continue
            focus=native.life(seed(a,i,y),age,focus,1)
            age+=1
        a.ages.append(age)
        a.eco.drivers[i]=replace(a.eco.drivers[i],focus=focus)
        pos=START+568*i
        struct.pack_into('<I',data,pos+112,age)
        struct.pack_into('<I',data,pos+188,focus)
        if str(i) in a.rookies:
            row=native.life(a.rookies[str(i)][1],mode=2)
            for off,j in [(116,4),(176,6),(164,7),(168,8),(192,10),(184,11),(196,12),(104,13),(108,14),(172,15),(508,3)]:
                struct.pack_into('<I',data,pos+off,row[j])
        if str(i) in a.progress:
            for off,value in zip((176,192,184),a.progress[str(i)]):
                struct.pack_into('<I',data,pos+off,value)
    a.base_laps=bytes(data)
    a.lap_data=a.base_laps
    if '6' in a.deals:
        import forniture
        forniture.engine(a,*a.deals['6'][:2])

def september(a,already=False):
    day=a.season.today
    if day.month<9:return
    if not already and not a.retirement_checked:
        protected={r[1] for r in a.driver_deals}|{r[1] for r in a.market.live.values()}|set(a.contracts.signed)
        if a.market.next_grid:protected.update(sum(a.market.next_grid,[]))
        for i,(start,age,month,_) in enumerate(a.birth):
            age+=day.year-start+int(month<=9)-int(month==1 or (str(i) in a.rookies and month<=9))
            if i not in protected and native.life(seed(a,i,day.year)^0x93f43211,age):
                a.retiring.add(i)
        free=a.retiring.intersection(a.candidates())-protected
        if free:
            generate(a,free,day.year)
            a.retiring.difference_update(free)
            a.debuts=sorted(free)
            from risultati import apply
            restore(a,dict(rookies=a.rookies,retiring=list(a.retiring),debuts=a.debuts))
            for k,row in a.progress.items():apply(a,int(k),row)
    a.retirement_checked=True
    a.mail.items=[e for e in a.mail.items if e.key not in ('retirements','debuts')]
    if a.debuts:
        a.mail.items.append(Notice(date(day.year,9,1),'debuts','Nuovi piloti disponibili',
            'Mercato piloti',(f'Esordienti liberi   {len(a.debuts)}','Consulta la lista dei piloti liberi.')))
        a.mail.items.sort(key=lambda e:e.day)
    if a.retiring:
        a.mail.items.append(Notice(date(day.year,9,1),'retirements','Ritiri a fine stagione',
            'Mercato piloti',(f'Piloti in uscita   {len(a.retiring)}','Consulta il mercato per i nomi.',
                              'Restano validi gli accordi firmati.')))
        a.mail.items.sort(key=lambda e:e.day)

def generate(a,free,year):
    rookies=a.rookies.copy()
    names=set(a.drivers)
    for i in sorted(free):
        key=seed(a,i,year)
        for retry in range(4096):
            row=native.life(key,mode=2)
            name=a.finance.names[row[0]]+' '+a.finance.names[71+row[1]]
            if name not in names:break
            key=(key+104729)&0xffffffff
        else:raise ValueError('Nomi esauriti')
        names.add(name)
        rookies[str(i)]=[year,key]
        a.progress.pop(str(i),None)
        a.pay.pop(str(i),None)
    a.rookies=rookies
