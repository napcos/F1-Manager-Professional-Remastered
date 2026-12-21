"""Bilancio stagionale sul fondale PCX 14 dell'edizione italiana."""
from PIL import Image,ImageDraw,ImageOps
from hd import face
from season import MONTHS

def amount(v):
    return f'{v:,}'.replace(',','.')

def accounts(a):
    c=a.cash
    inc,pil,mech,eng=[sum(r[k] for r in c.rows) for k in range(4)]
    staff_eng,staff_mech=c.staff_cost()
    eng+=staff_eng
    mech+=staff_mech
    pil+=sum(b+t for _,_,b,t in c.prizes.values())
    sponsor=a.finance.sponsors[c.sponsor[0]][0] if c.sponsor else 'Sponsor'
    costs,revenue,fees=c.shop.totals()
    left=[(101,'Banca',c.initial+c.credit(),10),(121,'Merchandising',revenue,12),(143,'Premi',sum(r[1] for r in c.prizes.values()),6),
          (164,sponsor,inc,0),(325,'Altri sponsor',0,None),(347,'Deficit',max(0,-c.balance),4)]
    right=[(101,'Banca',c.paid(),11),(121,'Merchandising',costs,13),(141,'Costruzioni',sum(v for _,v in c.construction),7),
           (152,'Gestione',sum(v for _,v in c.fees)+c.running_cost()+fees,8),(183,'Modulo vettura',sum(v for _,v in c.drawings),9),(194,'Parti vettura',c.spent-sum(v for _,v in c.fees+c.dismissals+c.construction+c.drawings),5),
           (205,'Materiali',c.supplies_paid(12),17),(216,'Trasporto',0,None),(227,'Gomme',c.supplies_paid(11),14),
           (238,'Carburante',c.supplies_paid(2),15),(249,'Motori',c.supplies_paid(6),16),(265,'Piloti',pil,1),
           (276,'Ingegneri',eng,3),(287,'Meccanici',mech,2),(305,'Tasse d’ingresso',0,None),
           (316,'Compensazioni',sum(v for _,v in c.dismissals),None),(327,'Multe',0,None),(347,'Surplus',max(0,c.balance),4)]
    return left,right

def draw(a,W,H):
    c=a.cash
    # Amplia le colonne conservando la scala delle scritte e dei fregi.
    u=min(W/810,H/460)
    def xy(x,y):return round(W/2+(x-405)*u),round(H/2+(y-230)*u)
    def box(x,y,r,b):return (*xy(x,y),*xy(r,b))
    src=a.skin.pcx[14]
    out=Image.new('RGB',(W,H),'#131313')
    def tile(x,y,r,b,l,t,z,q):
        X,Y,R,B=box(l,t,z,q)
        out.paste(src.crop((x,y,r,b)).resize((R-X,B-Y),Image.Resampling.LANCZOS),(X,Y))
    # Cornice esterna, dettagli, separatore e campo data.
    sx=[0,37,206,394,411,597,603,640]
    dx=[0,22,222,498,515,782,788,810]
    for i in range(len(sx)-1):
        tile(sx[i],0,sx[i+1],460,dx[i],0,dx[i+1],460)
    tile(37,0,367,45,22,0,352,45)
    tile(367,0,488,45,352,0,655,45)
    tile(488,0,603,45,655,0,788,45)
    tile(210,58,303,72,228,58,321,72)
    tile(303,58,365,72,321,58,469,72)
    tile(365,58,441,72,469,58,545,72)
    tile(441,58,492,72,545,58,680,72)
    tile(492,58,585,72,680,58,773,72)
    tile(38,390,268,428,23,390,787,428)
    d=ImageDraw.Draw(out)
    def text(x,y,label,size=9.6,anchor='lm',width=170,color='white'):
        font=max(6,round(size*u))
        while font>6 and face(font).getlength(label)>width*u:font-=1
        d.text(xy(x,y),label,font=face(font),fill=color,anchor=anchor,
               stroke_width=max(1,round(u*.38)),stroke_fill='#151515')
    def button(x,r,label,cmd):
        region=box(x,401,r,423)
        d.rounded_rectangle(region,round(10*u),fill='#171a1a',outline='#101010')
        d.rounded_rectangle(box(x+1,402,r-1,421),round(9*u),fill='#464949',outline='#929595',width=max(1,round(u*.7)))
        text((x+r)/2,411,label,12,'mm')
        a.buttons.append((*region,(cmd,0)))
    text(717,26,a.season.today.strftime('%d.%m.%Y'),11,'mm')
    a.buttons.append((*box(470,54,545,74),('monthly',0)))
    details=getattr(a,'account_line',-1)
    for side,rows in enumerate(accounts(a)):
        l,r=((229,487),(529,772))[side]
        for j,(y,label,value,field) in enumerate(rows):
            key=side*100+j
            region=box(l-2,y-5,r+2,y+5)
            a.buttons.append((*region,('account_line',key)))
            if key==details:
                d.rectangle(region,fill='#754622')
                text(51,205,label,10,width=136,color='#ffc970')
                if field in (6,10,11,12,13,14,15,16,17):
                    for m in range(1,13):
                        earned=sum(r[1] for r in a.cash.prizes.values() if r[0]==m)
                        if field==10:earned=c.credit(m)+(c.initial if m==1 else 0)
                        if field==11:earned=c.bank_month(m) if c.first<=m<c.first+len(c.rows) else 0
                        if field in (12,13):earned=c.shop.totals(m)[13-field]
                        if field in (14,15,16,17):earned=c.supplies_paid((11,2,6,12)[field-14],m)
                        if earned:
                            text(51,223+12*(m-1),MONTHS[m-1][:3],8.8)
                            text(191,223+12*(m-1),amount(earned),9,'rm',106)
                elif field in (7,8,9):
                    entries={7:c.construction,8:c.fees,9:c.drawings}[field]
                    for m in range(1,13):
                        paid=sum(cost for stamp,cost in entries if int(stamp[5:7])==m)
                        if field==8:paid+=c.shop.totals(m)[2]
                        if field==8 and c.first<=m<c.first+len(c.rows):paid+=c.management(m)
                        if paid:
                            text(51,223+12*(m-1),MONTHS[m-1][:3],8.8)
                            text(191,223+12*(m-1),amount(paid),9,'rm',106)
                elif field==5:
                    for m in range(1,13):
                        paid=sum(n*price for stamp,_,n,price,_ in a.orders if stamp[:4]==str(a.season.today.year) and int(stamp[5:7])==m)
                        paid+=sum(cost for stamp,cost in a.cash.repairs if int(stamp[5:7])==m)
                        if paid:
                            text(51,223+12*(m-1),MONTHS[m-1][:3],8.8)
                            text(191,223+12*(m-1),amount(paid),9,'rm',106)
                elif field is not None and a.cash.rows:
                    for m,row in enumerate(a.cash.rows,a.cash.first):
                        yy=223+12*(m-a.cash.first)
                        text(51,yy,MONTHS[m-1][:3],8.8)
                        text(191,yy,amount(a.cash.net_row(m)[field]),9,'rm',106)
                else:
                    text(51,225,'Capitale iniziale' if value else 'Nessun movimento',9,width=135)
                    text(191,244,amount(value),10,'rm')
            text(l,y,label,width=145)
            text(r,y,amount(value),anchor='rm',width=92)
        text(r,370,amount(sum(line[2] for line in rows)),10,'rm')
    button(344,481,'banca','bank')
    button(500,637,'annulla','cash_back')
    button(640,777,'OK','cash_ok')
    return out
