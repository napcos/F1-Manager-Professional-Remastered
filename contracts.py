"""Rinnovi dal 1998. Durate e criteri di accettazione sono ipotesi del prototipo."""
import native
from economy import money

class Contracts:
    def __init__(self):
        self.signed={}
        self.driver=None
        self.stage='draft'

    def load(self,app,data):
        self.__init__()
        if not isinstance(data,dict):return
        for i in app.pair:
            row=data.get(str(i))
            if isinstance(row,list) and len(row)==4 and all(type(n)==int for n in row):
                if 1<=row[0]<=3 and all(50<=n<=200 and n%5==0 for n in row[1:]):
                    self.signed[i]=row.copy()

    def open(self,app,slot):
        self.driver=app.pair[slot]
        self.base=app.eco.drivers[self.driver]
        self.stage='signed' if self.driver in self.signed else 'draft'
        self.terms=self.signed.get(self.driver,[1,100,100,100]).copy()
        app.screen='renew'

    def amounts(self):
        p=self.base
        return [v*n//100 for v,n in zip((p.annual,p.point,p.world),self.terms[1:])]

    def demand(self):
        return 100+self.base.talent//10+2*(self.terms[0]-1)

    def accepted(self):
        return bool(native.renewal(self.base.talent,*self.terms))

    def action(self,a,cmd,n):
        if self.stage=='signed' or self.driver in a.retiring:return
        if cmd=='terms' and 1<=abs(n)<=4:
            i=abs(n)-1
            lo,hi,step=(1,3,1) if i==0 else (50,200,5)
            self.terms[i]=max(lo,min(hi,self.terms[i]+(step if n>0 else -step)))
            self.stage='draft'
        elif cmd=='propose':
            self.stage='accepted' if self.accepted() else 'counter'
        elif cmd=='counter' and self.stage=='counter':
            self.terms[1:]=[((self.demand()*10-200+39)//40)*5,100,100]
            self.stage='draft'
        elif cmd=='sign' and self.stage=='accepted' and self.driver in a.pair:
            self.signed[self.driver]=self.terms.copy()
            self.stage='signed'
            a.mail.update_contracts(a)
            a.store()

def draw(a,btn,txt,d,rect,out):
    c=a.contracts
    p=c.base
    years=c.terms[0]
    gold='#ffcb62'
    a.skin.panel(out,rect(60,186,467,568))
    a.skin.panel(out,rect(550,186,828,568))
    a.skin.portrait(out,c.driver,rect(86,215,124,124))
    txt(230,246,f'TITOLARE  /  {a.season.today.year}',18,gold)
    txt(230,293,a.drivers[c.driver],27,width=270)
    for j,(key,value) in enumerate([('Scadenza',f'31.12.{a.season.today.year}'),('Stipendio annuo',money(p.annual)),('Premio per punto',money(p.point)),('Premio mondiale',money(p.world))]):
        y=390+j*54
        txt(85,y,key,19)
        txt(504,y,value,20,gold,anchor='rm')
    txt(85,628,'NUOVO IMPEGNO FISSO',18,gold)
    txt(85,680,money(years*c.amounts()[0]),30)
    txt(85,722,'Totale del periodo, premi esclusi',17,'#ddd1e8')
    if c.driver in a.retiring and c.stage!='signed':
        txt(580,227,'Ritiro annunciato • rinnovo non disponibile',23,gold)
        btn(580,660,305,56,'Indietro','details')
        return
    txt(580,227,f'Dal 01.01.{a.season.today.year+1} al 31.12.{a.season.today.year+years}',26,gold)
    rows=['Stagioni','Stipendio annuo','Premio per punto','Premio mondiale']
    for i,(label,value) in enumerate(zip(rows,[str(years)]+list(map(money,c.amounts())))):
        y=302+i*65
        txt(580,y,label,21)
        if i:txt(864,y,str(c.terms[i])+'%',18,'#d7c6ea',anchor='rm')
        if c.stage!='signed':
            btn(892,y-23,72,46,'−','terms',-i-1)
            btn(1276,y-23,72,46,'+','terms',i+1)
        txt(1120,y,value,22,anchor='mm')
    d.line(rect(578,538,766,0),fill='#a78c67')
    state={'draft':'Proposta da inviare','counter':'Il pilota chiede condizioni migliori.',
           'accepted':'Proposta accettata. Conferma per firmare.',
           'signed':'Rinnovo firmato e salvato.'}
    txt(581,573,state[c.stage],22,gold,width=760)
    txt(581,616,'La firma blocca la sostituzione del pilota.' if c.stage in ('accepted','signed') else 'Gli importi attuali restano invariati.',19,'#ded1e4')
    if c.stage=='counter':btn(580,668,392,55,'Usa controproposta','counter')
    if c.stage=='accepted':btn(991,668,355,55,'Firma rinnovo','sign',active=True)
    elif c.stage=='signed':btn(991,668,355,55,'Torna ai contratti','details')
    else:btn(991,668,355,55,'Invia proposta','propose',active=True)
