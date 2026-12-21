"""Preventivo separato dal saldo di carriera."""
import native
from assets import read_data
from pathlib import Path
from PIL import Image,ImageDraw
import subprocess
from economy import money
from detail import render as detail_render

class Finance:
    def __init__(self,iso,palette):
        raw=read_data(iso,'finance')
        self.sponsors=[]
        self.catalog=[]
        self.names=[]
        self.partners={}
        self.engines={}
        self.table=[]
        self.rates=[]
        self.workforce=[]
        self.levels=[]
        self.staff=[]
        self.engineers=[]
        self.engineer_terms=[]
        self.mechanic_rates=[]
        self.grades=[]
        self.department_data=[]
        self.head_traits=[]
        records=iter(native.people(raw,False))
        for line in raw.decode('cp850').splitlines():
            kind,*fields=line.split('\t')
            if kind=='Z':self.tyre_prices=list(map(int,fields))
            if kind=='Y':self.catalog.append((fields[0],*map(int,fields[1:])))
            if kind=='I':self.engineer_terms.append(tuple(map(int,fields)))
            if kind=='U':self.department_data.append(list(map(int,fields)))
            if kind=='H':self.head_traits.append(int(fields[0]))
            if kind=='G':self.grades.append(tuple(map(int,fields)))
            if kind=='L':self.crew_levels=list(map(int,fields))
            if kind=='K':self.mechanic_rates.append(int(fields[0]))
            if kind=='N':self.names.append(fields[0])
            if kind=='A':self.ads=list(map(int,fields))
            if kind=='F' and int(fields[1]) in (6,11,2,12):self.partners[int(fields[0])]=list(map(int,fields[1:]))
            if kind=='M':
                i,e,name,q,p,fee=fields
                self.fee=int(fee)
                self.engines[int(i)]=(int(e),name,int(q),int(p),self.fee)
            if kind=='P':self.rates.append(list(map(int,fields)))
            elif kind=='W':self.workforce.append(list(map(int,fields)))
            if kind=='C':self.contact=int(fields[0])
            elif kind=='B':self.table.append(list(map(int,fields)))
            elif kind=='S':
                name,stars,logo=fields
                im=Image.frombytes('P',(50,50),bytes.fromhex(logo))
                im.putpalette(palette)
                self.sponsors.append((name,int(stars),im.convert('RGB')))
            elif kind=='E':
                from engineers import Engineer
                self.engineers.append(Engineer(fields[0],*next(records)))
            elif kind=='T':
                self.levels.append(int(fields[0]))
                self.staff.append([])
            elif kind=='D':
                n,cost,who,pay=fields
                self.staff[-1].append((int(n),int(cost),who,int(pay)))
        if len(self.catalog)!=21:raise ValueError('Catalogo merchandising')
        self.initial_levels=self.levels.copy()
        if len(self.department_data)!=19 or len(self.head_traits)!=76 or len(self.grades)!=475 or len(self.engineer_terms)!=76 or len(self.mechanic_rates)!=95:raise ValueError("Dati premi personale")
        if len(self.rates)!=9 or len(self.workforce)!=19 or len(self.engineers)!=76 or len(self.sponsors)!=85 or len(self.staff)!=19 or len(self.table)!=5:
            raise ValueError('Archivio economico incompleto')
        self.reset()

    def reset(self):
        self.bank_amount,self.bank_years,self.bank_page=0,1,0
        self.simulator=False
        self.order=list(range(85))
        self.selected=0
        self.planned=None
        self.days=0
        self.sort=0
        self.principal,self.duration,self.rate=0,12,6

    def schedule(self):
        return native.schedule(self.principal,self.duration,self.rate)

    def snapshot(self,a):
        return [self.planned if self.planned is not None else -1,self.days,
                self.principal,self.duration,self.rate,a.months,*a.places,a.champion,*a.pair]

    def restore(self,a,values):
        limits=[(-1,84),(0,365),(0,20000000),(1,60),(0,30),(1,12),(0,6),(0,6),(-1,1),(0,58),(0,58)]
        if not isinstance(values,list) or len(values)!=len(limits):return
        if not all(type(v)==int and lo<=v<=hi for v,(lo,hi) in zip(values,limits)):return
        i,self.days,self.principal,self.duration,self.rate,a.months=values[:6]
        if i>=0:self.planned=self.selected=i
        if values[9:]==a.pair and not (values[6] and values[6]==values[7]):
            a.places=values[6:8]
            a.champion=values[8]


    def interest(self,team,i):
        stars=self.sponsors[i][1]
        return native.interest(stars,self.levels[team])

    def quote(self,team,i):
        if i is None:return 0
        mood=self.interest(team,i)
        if mood==5:return 0
        return self.table[self.sponsors[i][1]-1][mood-1]

    def engineer_pay(self,team):
        return native.payroll(p.annual for p in self.engineers if p.team==team+1)

    def project(self,app):
        team=app.team
        staff=self.staff[team]
        pilots=app.eco.project(app.pair,app.months,app.places,app.champion)
        result=native.forecast(app.months,[self.quote(team,self.planned),*pilots[0],*pilots[1],
            native.payroll(r[1] for r in staff),self.engineer_pay(team),self.contact,self.days])

        return (result[0],result[1]+app.driver_totals[0]*app.months,*result[2:])

    def offer(self,app):
        from balance import accounts
        income,expenses=[sum(row[2] for row in side[:-1]) for side in accounts(app)]
        loans=list(app.cash.active_loans())
        debt=sum(months*payment for _,months,payment in loans)
        out=(native.M*3)()
        native.bank_terms(self.bank_amount,self.bank_years,self.levels[app.team],len(loans),
                          debt,income,expenses,app.cash.balance,out)
        return (*out,loans,debt)

    def action(self,app,cmd,n):
        if cmd=='bank':self.simulator=False
        if cmd.startswith('bank_'):
            if app.screen!='bank' or self.simulator:return
            if cmd=='bank_sim':self.simulator=True
            elif cmd=='bank_step':self.bank_amount=max(0,min(20000000,self.bank_amount+n*1000))
            elif cmd=='bank_term':self.bank_years=max(1,min(5,self.bank_years+n))
            elif cmd=='bank_page':self.bank_page+=n
            elif cmd=='bank_accept':
                rate,_,allowed,loans,_=self.offer(app)
                if not allowed:return
                app.cash.loans.append([app.season.today.isoformat(),self.bank_amount,self.bank_years,rate])
                try:app.store()
                except Exception:
                    app.cash.loans.pop()
                    raise
                self.bank_page=len(loans)//5
                self.bank_amount=0
            return
        if cmd in ('sponsors','ledger','staff','bank'):
            app.screen=cmd
        elif cmd=='principal':self.principal=max(0,min(20000000,self.principal+n*250000))
        elif cmd=='duration':self.duration=max(6,min(60,self.duration+n*6))
        elif cmd=='rate':self.rate=max(0,min(30,self.rate+n))
        elif cmd=='clear_loan':self.principal,self.duration,self.rate=0,12,6
        elif cmd=='save_forecast':
            app.forecast=self.snapshot(app)
            app.store()
            app.message='saved'
        elif cmd=='sponsor':self.selected=n
        elif cmd=='sort_by':
            self.sort=n
            self.order.sort(key=lambda i:(0 if n==0 else -self.sponsors[i][1] if n==1 else self.interest(app.team,i),self.sponsors[i][0].casefold()))
            self.selected=self.order[0]
        elif cmd=='turn':
            k=self.order.index(self.selected)
            self.selected=self.order[(k//6+n)%15*6]
        elif cmd=='plan':
            if self.planned==self.selected:self.planned=None
            elif self.quote(app.team,self.selected):self.planned=self.selected
        elif cmd=='days':self.days=max(0,min(365,self.days+n))
        elif cmd=='clear_plan':self.planned=None;self.days=0
        elif cmd=='go_budget':
            app.from_finance=True
            app.screen='budget'

def draw_finance(app,btn,txt,d,rect,out):
    f=app.finance
    team=app.team
    def box(x,y,w,h):app.skin.panel(out,rect(x,y,w,h))
    def paste(i,x,y,s):
        l,t,r,b=rect(x,y,s,s)
        out.paste(detail_render(f.sponsors[i][2],(r-l,b-t),'sponsor',app.skin.detail),(l,t))
    def stars(i,x,y,w,h):
        for j in range(5):
            l,t,r,b=rect(x+j*w/5,y,h,h)
            import math
            pts=[]
            for k in range(10):
                a=k*math.pi/5-math.pi/2
                factor=1 if k%2==0 else .45
                pts.append(((l+r)/2+math.cos(a)*(r-l)*factor/2,(t+b)/2+math.sin(a)*(b-t)*factor/2))
            d.polygon(pts,fill='#ffb645' if j<f.sponsors[i][1] else '#55565c')
    for j,(label,cmd) in enumerate([('Sponsor','sponsors'),('Personale','staff'),('Banca','bank'),('Preventivo','ledger')]):
        btn(62+332*j,177,317,51,label,cmd,active=app.screen==cmd)
    if app.screen=='bank' and not f.simulator:
        rate,payment,allowed,loans,debt=f.offer(app)
        gold='#ffcb66'
        box(62,250,600,432)
        box(682,250,695,432)
        txt(90,287,'RICHIESTA DI PRESTITO',23,gold)
        txt(90,340,'Importo',21)
        txt(630,340,money(f.bank_amount),25,anchor='rm')
        for j,n in enumerate((-1000,-100,-1,1,100,1000)):
            btn(87+93*j,375,85,46,('+' if n>0 else '−')+{1:'1.000',100:'100mila',1000:'1 mln'}[abs(n)],'bank_step',n,sz=16)
        txt(90,466,'Durata in anni',21)
        btn(393,443,65,46,'−','bank_term',-1)
        txt(515,466,str(f.bank_years),23,anchor='mm')
        btn(571,443,65,46,'+','bank_term',1)
        for j,(name,value) in enumerate([('Tasso annuo',str(rate)+' %'),('Rata mensile',money(payment)),
                                         ('Interessi totali',money(payment*12*f.bank_years-f.bank_amount))]):
            txt(90,526+j*40,name,20)
            txt(630,526+j*40,value if allowed else '—',21,gold,300,'rm')
        status='Offerta disponibile' if allowed else 'Richiesta respinta' if f.bank_amount else 'Seleziona un importo'
        txt(90,650,status,20,gold)
        if allowed:btn(388,627,248,46,'Accetta prestito','bank_accept',sz=19)
        txt(710,287,'PRESTITI IN CORSO   '+str(len(loans))+' / 25',23,gold)
        txt(710,336,'Cassa',20)
        txt(1348,336,money(app.cash.balance),23,anchor='rm')
        txt(710,379,'Totale rate residue',20)
        txt(1348,379,money(debt),23,gold,320,'rm')
        xs=[825,1000,1090,1180,1348]
        for x,label in zip(xs,['Data','Capitale','Tasso','Mesi','Rata']):
            txt(x,432,label,18,gold,anchor='rm')
        last=max(0,(len(loans)-1)//5)
        f.bank_page=max(0,min(last,f.bank_page))
        start=5*f.bank_page
        for j,((stamp,principal,_,r),months,due) in enumerate(loans[start:start+5]):
            for x,v,w in zip(xs,['.'.join(stamp.split('-')[::-1]),money(principal),str(r)+'%',str(months),money(due)],[120,170,85,85,164]):
                txt(x,469+j*33,v,18,'white',w,'rm')
        if not loans:txt(710,488,'Nessun prestito in corso.',20)
        if f.bank_page:btn(710,627,156,43,'Precedenti','bank_page',-1,sz=18)
        if f.bank_page<last:btn(1190,627,156,43,'Successivi','bank_page',1,sz=18)
        btn(62,704,362,54,'Simulatore','bank_sim')
        txt(1372,731,'Le rate vengono addebitate a fine mese.',20,gold,880,'rm')
        return
    if app.screen=='bank':
        box(62,250,650,415)
        box(731,250,646,415)
        gold='#ffcb66'
        txt(92,295,'SIMULAZIONE PRESTITO',24,gold)
        for j,(name,cmd,value) in enumerate([('Capitale','principal',money(f.principal)),('Durata','duration',str(f.duration)+' mesi'),('Tasso annuo','rate',str(f.rate)+' %')]):
            y=371+j*86
            txt(93,y,name,22)
            btn(295,y-25,72,50,'−',cmd,-1)
            txt(490,y,value,22,anchor='mm')
            btn(615,y-25,72,50,'+',cmd,1)
        txt(92,624,'Quote capitale costanti, interessi sul debito residuo.',18,'#e1d6be',595)
        rows=f.schedule()
        interest=sum(i for _,i,_ in rows)
        txt(761,295,'PIANO DI RIMBORSO',24,gold)
        for j,(label,val) in enumerate([('Prima rata',sum(rows[0][:2])),('Ultima rata',sum(rows[-1][:2])),('Interessi complessivi',interest),('Totale da rimborsare',f.principal+interest),('Debito dopo '+str(app.months)+' mesi',rows[min(app.months,len(rows))-1][2])]):
            y=362+j*63
            txt(762,y,label,21)
            txt(1346,y,money(val),23,gold if j==3 else 'white',anchor='rm')
        btn(62,704,362,54,'Azzera prestito','clear_loan')
        btn(1015,704,362,54,'Torna alla banca','bank')
    elif app.screen=='sponsors':
        for j,label in enumerate(['Nome','Forza','Interesse']):
            btn(62+216*j,245,206,42,label,'sort_by',j,f.sort==j,18)
        page=f.order.index(f.selected)//6
        for j,i in enumerate(f.order[6*page:6*page+6]):
            y=300+j*66
            box(62,y,635,62)
            paste(i,69,y+4,54)
            txt(142,y+31,f.sponsors[i][0],21,width=346)
            stars(i,500,y+18,172,26)
            b=rect(62,y,635,62)
            if i==f.selected:d.rectangle(b,outline='#ffb545',width=3)
            app.buttons.append((*b,('sponsor',i)))
        btn(62,710,170,50,'‹','turn',-1)
        txt(380,735,f'{page+1} / 15',20,anchor='mm')
        btn(527,710,170,50,'›','turn',1)
        i=f.selected
        box(730,245,647,515)
        paste(i,765,276,147)
        txt(940,320,f.sponsors[i][0],31,width=411)
        stars(i,940,360,260,41)
        txt(766,475,'Interesse iniziale',21)
        txt(1340,475,['Molto alto','Alto','Medio','Basso','Nullo'][f.interest(team,i)-1],22,'#ffb545',anchor='rm')
        txt(766,528,'Importo base',21)
        val=f.quote(team,i)
        txt(1340,528,money(val) if val else 'Non disponibile',25,anchor='rm')
        if app.cash.sponsor:
            txt(766,584,'Firmato   /   '+f.sponsors[app.cash.sponsor[0]][0],20,'#ffcb62',566)
        else:txt(766,584,'Un solo sponsor fino a fine stagione.',20,'#d7cdb5',566)
        if i in f.partners:btn(766,621,572,58,'Fornitura','sign_sponsor',i,True,19)
        elif val:
            label='Rimuovi dal bilancio' if f.planned==i else 'Sostituisci nel bilancio' if f.planned is not None else 'Inserisci nel bilancio'
            btn(766,621,314,58,label,'plan',sz=18)
            if not app.cash.sponsor and app.season.today<app.season.end:
                btn(1094,621,244,58,'Contratto','sign_sponsor',i,True,19)
        btn(1010,697,328,48,'Fornitori','suppliers')
        txt(766,718,f.sponsors[f.planned][0] if f.planned is not None else '',18,width=232)
    elif app.screen=='staff':
        if app.crew_edit is not None:
            import meccanici
            return meccanici.draw(app,btn,txt,box)
        box(62,254,1314,420)
        btn(1080,620,276,43,'Motivazione','crew_morale',0,False,18)
        for x,label in [(82,'Reparto'),(333,'Ingegnere'),(711,'Quota ing.'),(949,'Meccanici'),(1158,'Quota reparto')]:
            txt(x,293,label,19,'#ffb545')
        for k,(n,cost,who,pay) in enumerate(f.staff[team]):
            y=353+65*k
            d.line(rect(84,y-33,1266,0),fill='#77766d')
            txt(82,y,['Progettazione','Produzione','Aerodinamica','Assemblaggio','Gara'][k],19)
            btn(320,y-23,356,46,who or 'Posto vacante','engineers',k,False,18)
            txt(711,y,money(pay//12),19)
            btn(926,y-23,189,46,str(n)+'  •  Gestisci','crew_open',k,False,17)
            txt(1158,y,money(cost//12),19)
        btn(62,702,348,51,'Elenco ingegneri','engineers',-1)
        level,count=app.engineers.pit_staff(app)
        delay=native.pit_delay(level,count)
        txt(465,726,f'Box   •   livello {level}/5   •   {count} meccanici   •   +{delay/100:.2f} s',18,width=575)
        txt(1372,726,money(native.payroll(c for _,c,_,_ in f.staff[team])+f.engineer_pay(team)),29,'#ffb545',anchor='rm')
    else:
        inc,pil,mech,eng,contact=f.project(app)
        rows=f.schedule()[:app.months]
        paid,total,cash=native.balance((inc,pil,mech,eng,contact),rows,app.eco.initial,f.principal)
        overhead=app.months*app.cash.management(min(12,max(app.cash.overhead_from,app.season.today.month)))
        total+=overhead
        cash-=overhead
        box(62,252,649,420);box(735,252,642,420)
        txt(89,297,app.teams[team],29,'#ffb545',580)
        for j,(label,value) in enumerate([('Capitale iniziale',app.eco.initial),
              (f.sponsors[f.planned][0] if f.planned is not None else 'Nessuno sponsor',inc),
              ('Prestito',f.principal),('Uscite previste',-total),('Cassa prevista',cash)]):
            y=350+53*j
            txt(89,y,label,20,width=287)
            txt(684,y,money(value),23,'#ffb545' if j==4 else 'white',anchor='rm')
        txt(89,625,'Debito residuo   '+money(rows[-1][2]),18,'#d7cdb5')
        quota='quota' if app.months==1 else 'quote'
        txt(761,297,f'Uscite   /   {app.months} {quota} e una gara',24,'#ffb545')
        for j,(label,value) in enumerate([('Piloti e premi',pil),('Ingegneri',eng),('Meccanici',mech),('Ricerca sponsor',contact),('Rate prestito',paid),('Gestione strutture',overhead)]):
            y=341+42*j
            txt(763,y,label,21)
            txt(1347,y,money(value),22,anchor='rm')
        txt(763,612,'Giorni di ricerca',19)
        btn(1025,587,76,48,'−','days',-1)
        txt(1169,611,str(f.days),21,anchor='mm')
        btn(1250,587,76,48,'+','days',1)
        btn(62,703,390,56,'Quote e risultati','go_budget')
        btn(475,703,420,56,'Azzera sponsor e giorni','clear_plan',sz=19)
        txt(1373,731,'Simulazione senza addebiti',19,'#ffc079',435,'rm')
