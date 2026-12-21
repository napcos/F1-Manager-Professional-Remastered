"""Ordini e incassi per Gran Premio. Il listino proviene dalla ISO italiana."""
from datetime import date
import native
from economy import money

FEE=2000
_quote=native.bind('merchandise355',native.I,native.P,native.c.c_uint,native.I,native.I,
                   native.I,native.I,native.I,native.I,native.MP)
_sales=native.bind('merchandise_sales355',native.I,native.I,native.I,native.I,native.I)

class Shop:
    def __init__(self,a,orders):
        self.catalog=a.finance.catalog
        self.year=a.season.today.year
        self.dates=a.season.dates
        self.orders=orders
        self.page=0
        self.item=0
        self.draft=None
        if type(orders)!=list:raise ValueError('Ordini merchandising')
        for row in orders:
            if type(row)!=list or len(row)!=8:raise ValueError('Ordine merchandising')
            stamp,i,material,price,lots,demand,prior,sales=row
            if (type(stamp)!=str or not date(1997,1,1)<=date.fromisoformat(stamp)<=a.season.today
                or date.fromisoformat(stamp).isoformat()!=stamp or type(sales)!=dict
                or any(type(x)!=int for x in row[1:7]) or not 0<=i<len(self.catalog)
                or not 0<=demand<=100 or prior<0 or (stamp[:4]==str(self.year) and prior)
                or not self.quote(a,i,material,price,lots,0)):
                raise ValueError('Dati merchandising')
            for gp,qty in sales.items():
                if (gp not in a.cash.prizes or type(qty)!=int or qty<=0
                    or self.dates[int(gp)].isoformat()<stamp):
                    raise ValueError('Vendite merchandising')
            if self.stock(row)<0:raise ValueError('Giacenza negativa')
        if len(self.active())>99:raise ValueError('Troppi ordini')

    def stock(self,row):
        return row[4]*self.catalog[row[1]][4]-row[6]-sum(row[7].values())

    def active(self):
        return [r for r in self.orders if self.stock(r)]

    def rollover(self):
        return [r[:6]+[r[6]+sum(r[7].values()),{}] for r in self.active()]

    def quote(self,a,i,material,price,lots,active=None):
        if not (1<=material<=price<1000000 and 1<=lots<100000000):return None
        if active is None:active=sum(r[1]==i for r in self.active())
        product=(native.I*5)(*self.catalog[i][1:])
        out=(native.M*4)()
        if _quote(product,a.seed,i,a.finance.levels[a.team],active,material,price,lots,out):
            return tuple(out)

    def finish(self,a,gp):
        group=a.finance.crew_levels[a.finance.levels[a.team]]
        for row in self.active():
            if str(gp) in row[7] or row[0]>self.dates[gp].isoformat():continue
            lot=self.catalog[row[1]][4]
            qty=_sales(group,lot,row[5],self.stock(row))
            if qty:row[7][str(gp)]=qty

    def totals(self,month=None,before=None):
        costs=revenue=fees=0
        for stamp,i,material,price,lots,_,_,sales in self.orders:
            day=date.fromisoformat(stamp)
            if day.year==self.year and (month is None or day.month==month) and (not before or day<before):
                costs+=material*lots*self.catalog[i][4]
                fees+=FEE
            for key,qty in sales.items():
                gp=self.dates[int(key)]
                if (month is None or gp.month==month) and (not before or gp<=before):revenue+=price*qty
        return costs,revenue,fees

    def net(self,before=None):
        costs,revenue,fees=self.totals(before=before)
        return revenue-costs-fees

    def action(self,a,cmd,n):
        if cmd=='shop_turn':
            self.item=(self.item+n)%len(self.catalog)
            self.draft=None
        elif cmd=='shop_select' and 0<=n<len(self.catalog):
            self.item=n
            self.draft=[*self.catalog[n][2:4],1]
        elif cmd=='shop_page':self.page=max(0,min(self.page+n,(len(self.orders)-1)//5))
        elif self.draft:
            material,price,lots=self.draft
            _,_,base,retail,_,_=self.catalog[self.item]
            if cmd=='shop_material':material=max(base,material+n)
            if cmd=='shop_price':price+=n
            if cmd=='shop_lots':lots=max(1,lots+n)
            price=max(price,retail+material-base)
            quote=self.quote(a,self.item,material,price,lots)
            if not quote:return
            self.draft=[material,price,lots]
            if cmd!='shop_buy' or not self.allowed(a,quote):return
            self.orders.append([a.season.today.isoformat(),self.item,*self.draft,quote[1],0,{}])
            try:a.store()
            except Exception:
                self.orders.pop()
                raise
            self.draft=None
            self.page=(len(self.orders)-1)//5

    def allowed(self,a,quote):
        return len(self.active())<99 and a.cash.balance-quote[3]>=-1000000

def draw(a,btn,txt,d,rect,out):
    shop=a.cash.shop
    gold='#ffcb66'
    for y,h in [(32,90),(135,116),(262,178),(452,319)]:
        a.skin.panel(out,rect(48,y,1344,h))
    txt(78,77,'MERCHANDISING',32,gold)
    txt(470,77,'Cassa  '+money(a.cash.balance),23,width=360)
    btn(860,51,222,52,'Bilancio','cash')
    btn(1102,51,260,52,'‹  Ufficio','office')
    btn(68,158,66,54,'‹','shop_turn',-1)
    btn(1306,158,66,54,'›','shop_turn',1)
    for j in range(5):
        i=(shop.item+j-2)%len(shop.catalog)
        name,_,base,price,_,_=shop.catalog[i]
        demand=shop.quote(a,i,base,price,1,0)[0]
        x=145+j*232
        btn(x,152,221,55,name,'shop_select',i,i==shop.item,20)
        d.rectangle(rect(x+8,218,156,11),fill='#17151c')
        d.rectangle(rect(x+8,218,156*demand/100,11),fill='#90da69')
        txt(x+214,224,str(demand)+'%',16,gold,48,'rm')
    if shop.draft:
        material,price,lots=shop.draft
        quote=shop.quote(a,shop.item,*shop.draft)
        _,demand,units,cost=quote
        for j,(label,cmd,value) in enumerate([('Materiale','shop_material',money(material)),
                                              ('Prezzo','shop_price',money(price)),
                                              ('Lotti da '+str(shop.catalog[shop.item][4]),'shop_lots',str(lots))]):
            x=76+292*j
            txt(x+131,298,label,20,gold,255,'mm')
            btn(x,322,55,47,'−',cmd,-1)
            txt(x+131,345,value,21,'white',145,'mm')
            btn(x+207,322,55,47,'+',cmd,1)
        txt(78,405,f'{units} pezzi   •   Domanda prevista {demand}%   •   Margine unitario {money(price-material)}',19,width=833)
        txt(966,298,'Produzione',18)
        txt(1360,298,money(cost),19,gold,220,'rm')
        txt(966,332,'Gestione',18)
        txt(1360,332,money(FEE),19,gold,220,'rm')
        if shop.allowed(a,quote):btn(962,363,400,53,'Via   −'+money(cost+FEE),'shop_buy')
        else:txt(962,390,'Limite ordini o credito superato',19,gold,width=400)
    else:
        txt(720,322,'Seleziona un articolo per preparare un ordine',25,gold,1100,'mm')
        txt(720,381,'Le barre indicano la domanda di base. Gli ordini aperti dello stesso articolo riducono la domanda.',19,'white',1250,'mm')
    xs=[290,433,560,698,818,955,1136,1360]
    for x,label in zip(xs,['Prodotto','Domanda','Pezzi','Venduti','Scorte','Prezzo','Produzione','Ricavi anno']):
        txt(x,482,label,18,gold,165,'rm')
    for j,row in enumerate(shop.orders[shop.page*5:shop.page*5+5]):
        stamp,i,material,price,lots,demand,prior,sales=row
        qty=lots*shop.catalog[i][4]
        values=[shop.catalog[i][0],str(demand)+'%',str(qty),str(prior+sum(sales.values())),str(shop.stock(row)),
                money(price),money(qty*material),money(price*sum(sales.values()))]
        y=521+j*31
        if not j%2:d.rectangle(rect(72,y-14,1296,29),fill='#20212c')
        for x,v,w in zip(xs,values,[210,138,120,125,110,130,170,215]):
            txt(x,y,v,17,'white',w,'rm')
    if not shop.orders:txt(80,534,'Nessun ordine registrato.',19)
    costs,revenue,fees=shop.totals()
    average=sum(r[5] for r in shop.orders)//max(1,len(shop.orders))
    txt(78,686,f'Ordini {len(shop.orders)}    •    Domanda media {average}%    •    Costi anno {money(costs+fees)}    •    Ricavi {money(revenue)}',19,gold,1270)
    txt(78,734,'Risultato stagionale   '+money(revenue-costs-fees),22,width=860)
    if shop.page:btn(975,712,180,44,'Precedenti','shop_page',-1,sz=18)
    if (shop.page+1)*5<len(shop.orders):btn(1170,712,190,44,'Successivi','shop_page',1,sz=18)
