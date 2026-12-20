"""Lettura statica dell'edizione italiana da CD. Nessun avvio del gioco DOS."""
import native
from assets import read_data
from dataclasses import dataclass
import subprocess
from pathlib import Path

@dataclass(frozen=True)
class Driver:
    annual:int
    point:int
    world:int
    experience:int
    intelligence:int
    talent:int
    focus:int
    motivation:int
    form:int
    aggression:int

    @property
    def installment(self):
        return self.annual//12

def generated_salary(talent,experience,form,focus):
    """Solo per il ramo di generazione a 0x32153, mai per ricalcolare i titolari."""
    return native.generated_salary(talent,experience,form,focus)

class Economy:
    def __init__(self,iso):
        output=read_data(iso,'economy')
        header,data=output.split(b'\n',1)
        self.initial,*self.points=map(int,header.split())
        if self.points!=[10,6,4,3,2,1]:raise ValueError('Punteggio sconosciuto')
        self.drivers=[Driver(*row) for row in native.people(data,True)]

    def project(self,pair,months,places,champion):
        if not (len(pair)==2 and len(set(pair))==2 and all(0<=i<59 for i in pair)
                and 1<=months<=12 and champion in (-1,0,1)
                and len(places)==2 and all(0<=p<=6 for p in places)
                and (not places[0] or places[0]!=places[1])):
            raise ValueError('Scenario incoerente')
        entries=[]
        for k,i in enumerate(pair):
            pilot=self.drivers[i]
            pts=self.points[places[k]-1] if places[k] else 0
            entries.extend((pilot.annual,pilot.point,pilot.world,pts))
        return native.costs(entries,months,champion)

def money(v):
    return '$ '+format(v,',').replace(',','.')

def panel(app,btn,txt,d,rect,out):
    eco=app.eco
    if app.screen=='budget':
        txt(62,202,'Quote mensili',20)
        btn(294,178,54,46,'−','months',-1)
        txt(395,202,str(app.months),23,anchor='mm')
        btn(440,178,54,46,'+','months',1)
        txt(1378,202,'Scenario di prova   /   Una gara, nessun addebito',20,'#b4c1c9',anchor='rm')
        costs=eco.project(app.pair,app.months,app.places,app.champion)
        for k,idx in enumerate(app.pair):
            x=62+k*670
            app.skin.panel(out,rect(x,257,642,295))
            txt(x+22,296,app.drivers[idx],27,width=590)
            txt(x+22,353,'Arrivo',19,'#b4c1c9')
            for pos in range(7):
                btn(x+118+pos*56,330,50,45,str(pos) if pos else '–','place_gp',7*k+pos,
                    app.places[k]==pos,19)
            btn(x+514,330,106,45,'Titolo','title_gp',k,app.champion==k,18)
            for j,label in enumerate(['Quote stipendio','Premio gara','Premio mondiale']):
                yy=411+j*50
                txt(x+22,yy,label,20,'#b4c1c9')
                txt(x+618,yy,money(costs[k][j]),22,anchor='rm')
        total=sum(map(sum,costs))
        for j,(label,val) in enumerate([('Capitale di riferimento',eco.initial),('Costo dei due piloti',total),
                                        ('Residuo teorico',eco.initial-total)]):
            x=62+j*450
            txt(x,610,label,21,'#b4c1c9')
            txt(x,664,money(val),34,'#ff9348',width=425)
        btn(62,726,210,56,'Azzera','reset_gp')
        txt(305,754,'– = nessun punto. Esclusi sponsor, personale tecnico e altri costi.',20,'#b4c1c9')
    else:
        selecting=app.screen=='offer'
        ids=[app.pair[app.slot],app.proposed] if selecting else app.pair
        for k,i in enumerate(ids):
            p=eco.drivers[i]
            x=62+670*k
            app.skin.panel(out,rect(x,186,642,492))
            app.skin.portrait(out,i,rect(x+532,197,88,88))
            head=['TITOLARE','CANDIDATO'][k] if selecting else 'PILOTA  0'+str(k+1)
            txt(x+24,218,head,17,'#ff9348')
            txt(x+24,263,app.drivers[i],31,width=487)
            for j,(key,value) in enumerate([('Stipendio base',p.annual),('Quota mensile',p.installment),
                                            ('Bonus per punto',p.point),('Bonus mondiale',p.world)]):
                yy=318+j*38
                txt(x+24,yy,key,20,'#c5ced4')
                txt(x+616,yy,money(value),21,anchor='rm')
            for j,(key,val) in enumerate([('Esperienza',p.experience),('Intelligenza',p.intelligence),
                                         ('Talento',p.talent),('Concentrazione',p.focus),('Motivazione',p.motivation),
                                         ('Forma',p.form),('Aggressività',p.aggression)]):
                xx=x+24+302*(j//4);yy=489+49*(j%4)
                txt(xx,yy,key,17,width=228)
                txt(xx+278,yy,str(val),18,anchor='rm')
                d.rectangle(rect(xx,yy+17,278,5),fill='#475360')
                if val:d.rectangle(rect(xx,yy+17,278*val/100,5),fill='#f27d30')
        if selecting:
            diff=eco.drivers[ids[1]].installment-eco.drivers[ids[0]].installment
            txt(62,740,'Differenza mensile   '+('+' if diff>0 else '')+money(diff),24)
            btn(942,706,432,66,'Conferma sostituzione','replace',app.proposed,True)
        else:
            btn(62,706,425,66,'Simula costi','budget',active=True)
            for k,i in enumerate(app.pair):
                label='Accordo firmato' if i in app.contracts.signed else 'Rinnova'
                if i in app.market.live:label=f'Mercato {app.season.today.year+1}'
                btn(512+442*k,706,422,66,f'{label}  /  Pilota {k+1}','renew',k)

class DosRandom:
    """Stato esplicito per test ripetibili. Il seed del gioco va ancora determinato."""
    def __init__(self,seed):
        self.state=seed & 0xffffffff

    def draw(self,low,high):
        import ctypes
        state=ctypes.c_uint32(self.state)
        value=native.draw_salary(state,low,high)
        self.state=state.value
        return value

def rival_salary(annual,rng):
    """Singolo ramo a 0x32832. Non simula il calendario né le trattative."""
    return annual//100*rng.draw(80,120)
