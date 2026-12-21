"""Registro di cassa 1997. Le previsioni non generano movimenti."""
import calendar
from datetime import date
import native
from economy import money
from season import MONTHS

def end(m,year=1997):
    return date(year,m,calendar.monthrange(year,m)[1])

def next_month(day):
    return day.month+int(day==end(day.month,day.year))

def first_payment(stamp):
    day=date.fromisoformat(stamp)
    return 12*day.year+next_month(day)

class Cash:
    def __init__(self,a,state=None,loans=None):
        self.loans=[] if loans is None else loans
        if type(self.loans)!=list:raise ValueError('Prestiti')
        deadlines=[]
        previous='1997-01-01'
        for row in self.loans:
            if type(row)!=list or len(row)!=4:raise ValueError('Prestito')
            stamp,principal,years,rate=row
            if (type(stamp)!=str or not previous<=stamp<=a.season.today.isoformat()
                or date.fromisoformat(stamp).isoformat()!=stamp
                or any(type(v)!=int for v in row[1:]) or not 1000<=principal<=20000000
                or principal%1000 or not 1<=years<=5 or not 7<=rate<=28):
                raise ValueError('Condizioni prestito')
            start=first_payment(stamp)
            deadlines=[d for d in deadlines if d>start]
            if len(deadlines)>=25:raise ValueError('Troppi prestiti')
            deadlines.append(start+12*years)
            previous=stamp
        self.year=a.season.today.year
        self.supplies=(state or {}).get('supplies',[])
        if type(self.supplies)!=list:raise ValueError('Forniture')
        trips=set()
        tests={}
        material_fees={}
        # Il quinto campo indica il lotto per i materiali, il GP per gomme e carburante.
        for row in self.supplies:
            if type(row)!=list or len(row)!=5:raise ValueError('Movimento fornitura')
            stamp,g,gross,cost,gp=row
            day=date.fromisoformat(stamp)
            if (day.year!=self.year or day>a.season.today or day.isoformat()!=stamp
                or any(type(v)!=int for v in row[1:]) or g not in (2,6,11,12)
                or not 0<=cost<=gross<=200000000):
                raise ValueError('Importo fornitura')
            if g==12:
                lot=gp
                if not 0<=lot<len(a.orders) or lot in material_fees or a.orders[lot][0]!=stamp:
                    raise ValueError('Lotto materiali')
                _,_,qty,price,_=a.orders[lot]
                spec=a.specs[lot]
                if not spec or type(spec[2])!=int:raise ValueError('Qualità materiali')
                _,fee,expected,_,_,_=native.factory_cost(price,qty,spec[2],0,0,0)
                if gross!=expected:raise ValueError('Consumo materiali')
                material_fees[lot]=[stamp,fee]
            elif g==6:
                if gp!=-1:raise ValueError('Spesa motore')
            elif -18<=gp<=-2:
                # Una sola uscita privata al giorno. Il codice -2-indice distingue la pista dal GP.
                circuit,groups=tests.setdefault(day,(gp,set()))
                if (day>=a.season.today or circuit!=gp or g in groups
                    or any(0<=(race-day).days<=3 for race in a.season.dates)
                    or (g==11 and gross not in a.finance.tyre_prices)
                    or (g==2 and gross!=native.private_run(a.tracks[-2-gp][1],0,0)[1])):
                    raise ValueError('Spesa collaudo')
                groups.add(g)
            elif (not 0<=gp<len(a.season.dates) or day!=a.season.dates[gp] or (gp,g) in trips):
                raise ValueError('Spesa trasferta')
            else:trips.add((gp,g))
        if any(groups!={2,11} for _,groups in tests.values()):raise ValueError('Collaudo incompleto')
        if any((gp,13-g) not in trips for gp,g in trips):raise ValueError('Trasferta incompleta')
        self.orders=a.orders
        self.builds=a.builds
        self.quotes=a.build_quotes
        self.original=[sum(k==kind for k,_ in a.plots)-sum(t==kind for _,_,t in a.builds)
                       for kind in range(1,6)]
        self.prizes=(state or {}).get('prizes',{})
        for k,r in self.prizes.items():
            if (k not in a.weekends or len(a.weekends[k]['sessions'])!=3 or len(r)!=4
                    or r[0]!=a.season.dates[int(k)].month
                    or any(type(v)!=int or not 0<=v<=10**12 for v in r)):
                raise ValueError('Premi GP')
        self.fees=[[r[4],a.finance.fee] for r in a.deals.values() if date.fromisoformat(r[4]).year==a.season.today.year]
        # Una risoluzione anticipata non rimborsa le spese di firma.
        self.fees.extend([r[5],a.finance.fee] for k,r in a.promises.items()
                         if k not in a.deals and int(r[5][:4])==self.year)
        self.fees.extend(material_fees.values())
        self.staff_prizes=(state or {}).get('staff_prizes',{})
        for k,r in self.staff_prizes.items():
            if k not in self.prizes or type(r)!=list or len(r)!=3 or any(type(v)!=int or not 0<=v<=10**12 for v in r):
                raise ValueError('Premi del personale non validi')
        self.dismissals=(state or {}).get('dismissals',[])
        for stamp,cost in self.dismissals:
            if date.fromisoformat(stamp)>a.season.today or type(cost)!=int or not 0<=cost<=10**12:raise ValueError('Penale')
        self.repairs=(state or {}).get('repairs',[])
        if type(self.repairs)!=list:raise ValueError('Riparazioni')
        for stamp,cost in self.repairs:
            if date.fromisoformat(stamp)>a.season.today or type(cost)!=int or not 0<=cost<=150000000:raise ValueError('Riparazione')
        self.drawings=(state or {}).get('drawings',[])
        if type(self.drawings)!=list:raise ValueError('Progettazione')
        for stamp,cost in self.drawings:
            day=date.fromisoformat(stamp)
            if day.year!=self.year or day>a.season.today or type(cost)!=int or not 0<cost<=2550000:
                raise ValueError('Spesa progetto')
        self.initial=a.history[-1]['balance'] if a.history else a.eco.initial
        self.rows=[]
        self.sponsor=None
        self.agreed=0
        self.first=next_month(a.season.today)
        # I mesi già chiusi con la 0.3.47 rimangono invariati.
        self.overhead_from=(state or {}).get('overhead_from',self.first)
        if type(self.overhead_from)!=int or not 1<=self.overhead_from<=self.first:
            raise ValueError('Decorrenza gestione')
        if state is None:return
        first=state['first']
        rows=state['rows']
        if not (type(first)==int and 1<=first<=self.first and len(rows)==self.first-first):
            raise ValueError('Periodo contabile non valido')
        if self.overhead_from<first:raise ValueError('Gestione prima della carriera')
        self.first=first
        if state['sponsor'] is not None:
            i,m=state['sponsor']
            if not (type(i)==type(m)==int and 0<=i<85 and first<=m<=min(12,next_month(a.season.today))
                    and a.finance.quote(a.team,i)>0):raise ValueError('Sponsor non valido')
            self.sponsor=[i,m]
            self.agreed=state.get('agreed',a.finance.quote(a.team,i))
            if type(self.agreed)!=int or not 0<self.agreed<=10**12:
                raise ValueError('Importo sponsor non valido')
        for m,row in enumerate(rows,first):
            if (not isinstance(row,list) or len(row)!=5 or
                not all(type(v)==int and abs(v)<10**12 for v in row) or min(row[:4])<0 or
                row!=native.close_month(self.annual(a,m),m,*row[1:4],self.gross-self.management(m))):
                raise ValueError('Saldo mensile non valido')
            self.rows.append(row)

    def management(self,m):
        if m<self.overhead_from:return 0
        cutoff=end(m,self.year).isoformat()
        counts=self.original.copy()
        investment=0
        for stamp,slot,kind in self.builds:
            if stamp>=cutoff:continue
            counts[kind-1]+=1
            if stamp[:4]==str(self.year):investment+=self.quotes[slot-1][kind-1][0]
        return native.overhead(counts,investment)

    def running_cost(self):
        return sum(self.management(m) for m in range(self.first,self.first+len(self.rows)))

    @property
    def construction(self):
        return [(stamp,self.quotes[slot-1][kind-1][0]) for stamp,slot,kind in self.builds if stamp[:4]==str(self.year)]

    @property
    def spent(self):
        return sum(cost for _,cost in self.fees+self.repairs+self.dismissals+self.construction+self.drawings)+sum(n*cost for stamp,_,n,cost,_ in self.orders if stamp[:4]==str(self.year))

    def supplies_paid(self,group=None,month=None,before=None):
        return sum(cost for stamp,g,_,cost,_ in self.supplies if (group is None or group==g)
                   and (not month or int(stamp[5:7])==month)
                   and (not before or date.fromisoformat(stamp)<before))

    def staff_cost(self,month=None):
        rows=[r for k,r in self.staff_prizes.items() if month is None or self.prizes[k][0]==month]
        return sum(r[0]+r[2] for r in rows),sum(r[1] for r in rows)

    def add_bonuses(self,row,m):
        eng,mech=self.staff_cost(m)
        row[1]+=sum(b+t for month,_,b,t in self.prizes.values() if month==m)
        row[2]+=mech
        row[3]+=eng

    def sport(self,m=12):
        costs=sum(sum(r) for k,r in self.staff_prizes.items() if self.prizes[k][0]<=m)
        return sum(inc-bonus-title for month,inc,bonus,title in self.prizes.values() if month<=m)-costs

    def active_loans(self):
        current=12*self.year+self.first+len(self.rows)
        for row in self.loans:
            remaining=first_payment(row[0])+12*row[2]-current
            if remaining>0:
                yield row,remaining,native.bank_payment(*row[1:])

    def bank_month(self,m):
        return sum(native.bank_payment(*row[1:]) for row in self.loans
                   if 0<=12*self.year+m-first_payment(row[0])<12*row[2])

    def credit(self,month=None):
        return sum(row[1] for row in self.loans if int(row[0][:4])==self.year
                   and (month is None or int(row[0][5:7])==month))

    def paid(self,through=12):
        return sum(self.bank_month(m) for m in range(self.first,min(through+1,self.first+len(self.rows))))

    @property
    def balance(self):
        return self.gross-self.spent+self.sport()+self.credit()-self.paid()+self.shop.net()-self.supplies_paid()

    def net_row(self,m):
        row=self.rows[m-self.first].copy()
        row[-1]-=sum(n*price for stamp,_,n,price,_ in self.orders if stamp[:4]==str(self.year) and date.fromisoformat(stamp)<end(m,self.year))
        row[-1]-=sum(cost for stamp,cost in self.fees+self.repairs+self.dismissals+self.construction+self.drawings if stamp[:4]==str(self.year) and date.fromisoformat(stamp)<end(m,self.year))
        row[-1]+=self.sport(m)-self.paid(m)+self.shop.net(end(m,self.year))-self.supplies_paid(before=end(m,self.year))
        row[-1]+=sum(r[1] for r in self.loans if int(r[0][:4])==self.year and date.fromisoformat(r[0])<end(m,self.year))
        self.add_bonuses(row,m)
        return row

    @property
    def gross(self):
        return self.rows[-1][-1] if self.rows else self.initial

    def snapshot(self):
        state=dict(first=self.first,rows=self.rows,sponsor=self.sponsor)
        if self.rows:state["overhead_from"]=self.overhead_from
        if self.staff_prizes:state['staff_prizes']=self.staff_prizes
        if self.prizes:state['prizes']=self.prizes
        if self.dismissals:state["dismissals"]=self.dismissals
        if self.drawings:state['drawings']=self.drawings
        if self.supplies:state["supplies"]=self.supplies
        if self.repairs:state['repairs']=self.repairs
        if self.sponsor:state['agreed']=self.agreed
        return state

    def annual(self,a,m):
        return self.agreed if self.sponsor and m>=self.sponsor[1] else 0

    def payments(self,a):
        return (native.payroll(a.eco.drivers[i].annual for i in a.pair)+a.driver_totals[0],
                native.payroll(r[1] for r in a.finance.staff[a.team]),
                a.finance.engineer_pay(a.team))

    def commitments(self,a):
        m=next_month(a.season.today)
        wages=self.payments(a)
        terms=[]
        slots=[]
        for i in a.pair:
            row=a.market.live.get(i)
            if i in a.contracts.signed:
                years,rate=a.contracts.signed[i][:2]
                who=i
            elif row and row[4]=='signed':
                who,rate,years=row[1],row[2],1
            else:
                who=i
                years=rate=0
            deal=next((r for r in a.driver_deals if r[0]<=2 and r[1]==who),None)
            if deal:years=deal[3]-a.season.today.year
            terms.extend((deal[4] if deal else a.eco.drivers[who].annual,rate,years))
            slots.append((who,years))
        values=list(native.contract_summary([m,self.annual(a,m),self.balance,*wages,*terms]))
        values[2]-=sum(self.management(j)+self.bank_month(j) for j in range(m,13))
        values[3]+=a.driver_totals[1]
        values[4]+=a.driver_totals[2]
        return wages,slots,tuple(values)

    def estimate(self,a,m,annual=None):
        return native.close_month(self.annual(a,m) if annual is None else annual,m,
                                  *self.payments(a),self.gross-self.management(m))

    def settle(self,a):
        for m in range(self.first+len(self.rows),next_month(a.season.today)):
            self.rows.append(self.estimate(a,m))

    def sign(self,a,i):
        m=next_month(a.season.today)
        if i in a.finance.partners or self.sponsor or m>12 or not 0<=i<85 or not a.finance.quote(a.team,i):return
        self.sponsor=[i,m]
        self.agreed=a.finance.quote(a.team,i)
        a.store()

    def report(self,m):
        if not self.first<=m<self.first+len(self.rows):
            return ['Periodo precedente alla gestione di cassa.','Nessun movimento retroattivo.']
        inc,pil,mech,eng,saldo=self.net_row(m)
        return ['Sponsor   +'+money(inc),'Piloti   −'+money(pil),
                'Meccanici e ingegneri   −'+money(mech+eng),'Gestione   −'+money(self.management(m)),'Saldo   '+money(saldo)]+(['Rate banca   −'+money(self.bank_month(m))] if self.bank_month(m) else [])

def draw(a,btn,txt,d,rect,out):
    f=a.finance
    c=a.cash
    gold='#ffcb62'
    m=next_month(a.season.today)
    a.skin.panel(out,rect(60,185,1320,560))
    if a.screen=='commitments':
        wages,slots,values=c.commitments(a)
        income,expenses,closing,annual,total,*salaries=values
        txt(95,222,f'{a.season.today.year}   /   STIPENDI MENSILI',23,gold)
        txt(754,222,'FINO AL 31 DICEMBRE',23,gold)
        for j,(label,value) in enumerate(zip(('Piloti','Meccanici','Ingegneri'),wages)):
            y=271+j*43
            txt(95,y,label,21)
            txt(650,y,money(value),22,width=250,anchor='rm')
        for j,(label,value) in enumerate((('Sponsor da incassare',income),('Stipendi da pagare',expenses),('Cassa prevista',closing))):
            y=271+j*43
            txt(754,y,label,21)
            txt(1340,y,money(value),22,gold if j==2 else 'white',275,'rm')
        txt(95,403,'La cassa prevista include anche la gestione delle strutture fino a dicembre   −'+money(sum(c.management(j) for j in range(m,13))),18,width=1220)
        d.rectangle(rect(95,431,1245,2),fill='#77746b')
        txt(95,470,f'{a.season.today.year+1}   /   CONTRATTI PILOTI FIRMATI',23,gold)
        for j,(who,years) in enumerate(slots):
            y=522+j*46
            txt(95,y,'Sedile '+str(j+1),20,gold)
            txt(265,y,a.drivers[who] if years else 'Nessuna firma',22,width=480)
            if years:
                txt(785,y,str(years)+(' anno' if years==1 else ' anni'),20)
                txt(1340,y,money(salaries[j])+' / anno',21,width=360,anchor='rm')
        txt(95,634,f'Stipendi {a.season.today.year+1}',20)
        txt(650,634,money(annual),23,gold,300,'rm')
        txt(754,634,'Intera durata',20)
        txt(1340,634,money(total),23,gold,300,'rm')
        txt(95,696,'Collaudatori inclusi • '+money(a.driver_totals[1])+' annui. Premi esclusi.',18,width=1200)
        return
    if a.screen=='monthly':btn(815,57,330,64,'Impegni contrattuali','commitments',sz=20)
    if a.screen=='sign_sponsor':
        i=a.signing
        amount=f.quote(a.team,i)
        total=amount-amount*(m-1)//12
        txt(108,255,f.sponsors[i][0],36,gold,1150)
        txt(108,337,f'Contratto esclusivo fino al 31 dicembre {a.season.today.year}',26)
        txt(108,411,'Importo annuo',22)
        txt(1298,411,money(amount),25,anchor='rm')
        txt(108,470,'Primo incasso il '+end(m,a.season.today.year).strftime('%d.%m.%Y'),22)
        txt(1298,470,money(c.estimate(a,m,amount)[0]),25,anchor='rm')
        txt(108,529,'Incassi da qui a fine stagione',22)
        txt(1298,529,money(total),25,gold,anchor='rm')
        txt(108,592,'Dopo la firma non potrai cambiare sponsor durante la stagione.',20)
        btn(103,651,400,58,'Annulla','sponsors')
        btn(840,651,461,58,'Firma contratto','confirm_sponsor',i,True)
        return
    txt(90,224,'CASSA   /   '+a.season.today.strftime('%d.%m.%Y'),22,gold)
    txt(474,224,money(c.balance),29,gold if c.balance>=0 else '#ff8573')
    txt(1340,224,'Sponsor   •   '+(f.sponsors[c.sponsor[0]][0] if c.sponsor else 'Nessun contratto'),20,width=470,anchor='rm')
    xs=[338,474,610,746,882,1018,1154,1340]
    txt(90,284,'Mese',18,gold)
    for x,label in zip(xs,['Sponsor','Premi GP','Piloti','Meccanici','Ingegneri','Gestione','Rate','Saldo']):
        txt(x,284,label,18,gold,180,'rm')
    for j in range(len(c.rows)):
        row=c.net_row(c.first+j)
        row.insert(-1,c.management(c.first+j))
        row.insert(-1,c.bank_month(c.first+j))
        row.insert(1,sum(v for month,v,_,_ in c.prizes.values() if month==c.first+j))
        y=321+j*28
        if j%2==0:d.rectangle(rect(82,y-13,1270,26),fill='#21202c')
        txt(90,y,MONTHS[c.first+j-1],17)
        for k,(x,v) in enumerate(zip(xs,row)):
            txt(x,y,('−' if k in (2,3,4,5,6) else '')+money(v),17,gold if k==7 else 'white',180 if k==7 else 130,'rm')
    if not c.rows:txt(90,350,'Nessuna chiusura registrata. Gli stipendi vengono pagati a fine mese.',20)
    if m<=12:
        row=c.estimate(a,m)
        row[-1]+=c.sport()-c.spent+c.credit()-c.paid()-c.bank_month(m)+c.shop.net()-c.supplies_paid()
        row.insert(-1,c.management(m))
        row.insert(-1,c.bank_month(m))
        c.add_bonuses(row,m)
        row.insert(1,sum(v for month,v,_,_ in c.prizes.values() if month==m))
        txt(90,692,'Stima '+end(m,a.season.today.year).strftime('%d/%m'),18,gold)
        for k,(x,v) in enumerate(zip(xs,row)):
            txt(x,692,('−' if k in (2,3,4,5,6) else '')+money(v),17,gold,180 if k==7 else 130,'rm')
    else:txt(90,692,'Stagione conclusa',20,gold)
