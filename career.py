"""Carriere locali, stagione 1997."""
import weekend,partenza,treni
import merchandising
import native,cantieri,cash,balance,production,tecnica,prove
from assets import read_data
import argparse,copy,os,subprocess,tempfile,time
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps
from offices import Offices
from desk import Desk
import meccanici
import contracts,market,engineers,pilot,mercato_tecnici
from messages import Mail,draw_mail
from season import Season,draw_calendar,office_clock,race_alert
import forniture, annata, ricambio, risultati
from finance import Finance,draw_finance
from economy import Economy,panel,money
from hd import ROOT,face

VERSION=(ROOT/'VERSION').read_text().strip()
ORANGE='#f78430'
MUTED='#b4c1c9'

class Career(Offices):
    wide_art=True
    use_classic=True
    # Raggruppamenti provvisori per l'edizione italiana.
    pools=((0,1,2,3),(4,5,6,7,8),(9,10,11,12,13,14,15,16,17,18),tuple(range(19)))
    level=3
    focus=0
    driver_focus=0
    driver_ops=(('profile',0),('pick',0),('profile',1),('pick',1),('swap',0),('details',0),('budget',0))

    def __init__(self,iso,base):
        super().__init__(iso,base/'note.json')
        self.desk=Desk(iso)
        self.climate=read_data(iso,'climate')
        self.lap_data=read_data(iso,'laps')
        self.base_laps=self.lap_data
        self.source_laps=self.base_laps
        self.volumes=list(map(int,read_data(iso,'cargo').split()))
        self.damage_types=self.volumes[11:]
        self.volumes=self.volumes[:11]
        self.cargo=None
        self.tables=read_data(iso,'technical')
        self.season=Season(iso)
        self.mail=Mail(self)
        self.contracts=contracts.Contracts()
        self.enhanced=self.rooms
        self.original=False
        self.inventory=self.confirm_order=False
        self.department=0
        self.eco=Economy(iso)
        self.finance=Finance(iso,self.skin.sponsor_palette)
        self.engineers=engineers.Directory(self)
        self.from_finance=False
        self.folder=base/'carriere'
        self.folder.mkdir(parents=True,exist_ok=True)
        rows=read_data(iso,'roster').decode('cp850').splitlines()
        self.teams=[];self.pairs=[]
        for row in rows:
            name,a,b=row.split('\t')
            self.teams.append(name)
            self.pairs.append([int(a),int(b)])
        self.original_pairs=copy.deepcopy(self.pairs)
        self.original_drivers=self.eco.drivers.copy()
        self.history=[]
        self.drivers=self.pages[1]
        self.free=set(range(len(self.drivers))).difference(*self.pairs)
        self.screen='home'
        self.team=self.slot=self.page=0
        self.return_to='office'
        self.message=''
        self.refresh()

    def refresh(self):
        self.saves=[]
        self.save_dates={}
        for f in self.folder.glob('*/carriera.json'):
            try:
                j=annata.load(f,self.original_pairs)
                team,pair=j['team'],j['pair']
                self.save_dates[f]=Season.read_date(j.get("date"))
                self.saves.append((f.stat().st_mtime_ns,f,team,pair))
            except (OSError,ValueError,TypeError,KeyError,IndexError):continue
        self.saves.sort(reverse=True)

    def snapshot(self):
        state={'cash':self.cash.snapshot(),'staff_changes':self.engineers.changes,'market':self.market.history,'renewals':self.contracts.signed,'version':VERSION,'team':self.team,'pair':self.pair,'production':self.production,'forecast':self.forecast,'date':self.season.today.isoformat(),'read_mail':sorted(self.mail.read)}
        if self.cash.shop.orders:state['merchandising']=self.cash.shop.orders
        if self.cash.loans:state["loans"]=self.cash.loans
        state["manufacturing"]=production.snapshot(self)
        if self.builds:state['builds']=self.builds
        if self.debuts:state["debuts"]=self.debuts
        if self.morale!=self.finance.department_data[self.team][1:]:state['morale']=self.morale
        if self.driver_wait:state['driver_wait']=self.driver_wait
        if self.driver_deals:state['driver_deals']=self.driver_deals
        if self.crew_changed:
            meccanici.refresh(self)
            state['mechanics']=dict(month=self.crew_month,rows=self.crew)
        if self.engineers.modified:state["technical_market"]=mercato_tecnici.snapshot(self.engineers)
        if self.progress:state["progress"]=self.progress
        if self.rookies:state["rookies"]=self.rookies
        if self.retirement_checked:state["retiring"]=sorted(self.retiring)
        elif self.retiring:state["pending_retirements"]=sorted(self.retiring)
        if self.market.next_grid is not None:state["next_grid"]=self.market.next_grid
        if self.supply_start:state['supply_start']=self.supply_start
        if self.promises:state['promises']=self.promises
        if self.deals:state["deals"]=self.deals
        if self.tries:state.update(tries=self.tries,bid_year=self.season.today.year)
        if self.cargo:state["cargo"]=self.cargo
        if self.weekends:state["weekends"]=self.weekends
        if self.orders:state['orders']=self.orders
        if self.history:state.update(history=self.history,roster=[self.pair if t==self.team else p for t,p in enumerate(self.pairs)],pay=self.pay)
        return state

    def store(self):
        native.save(self.path,self.snapshot(),self.pairs)

    def start(self,index=None):
        self.deals,self.tries,self.promises={},{},{}
        self.driver_wait={}
        self.driver_deals=[]
        self.driver_totals=[0]*4
        self.progress={}
        self.retirement_checked=False
        self.lap_data=self.base_laps
        self.finance.levels=self.finance.initial_levels.copy()
        self.season.reset()
        annata.restore(self,{})
        self.mail=Mail(self)
        self.cargo=None
        self.supply_start={}
        self.weekends={}
        self.market=market.Market(self)
        self.market.notices(self)
        self.contracts=contracts.Contracts()
        self.mail.update_contracts(self)
        self.mail.reset(self.season.today)
        self.forecast=None
        self.production=[0]*9
        self.orders=[]
        production.setup(self)
        if index is None:
            tecnica.restore(self,{'seed':int.from_bytes(os.urandom(4),'little')})
        self.inventory=self.confirm_order=False
        self.part=self.vehicle=0
        if index is None:
            prove.restore(self,{})
            ricambio.restore(self,{})
            directory=Path(tempfile.mkdtemp(dir=self.folder,prefix='1997-'))
            self.path=directory/'carriera.json'
            self.pair=self.pairs[self.team].copy()
            cantieri.restore(self,[])
            self.cash=cash.Cash(self)
            self.cash.shop=merchandising.Shop(self,[])
            meccanici.restore(self,None)
            self.engineers.reset(self)
            self.market=market.Market(self)
            self.mail.update_contracts(self)
            self.store()
        else:
            self.path=self.saves[index][1]
            data=annata.load(self.path,self.original_pairs)
            annata.restore(self,data)
            self.weekends=weekend.restore(data.get("weekends",{}))
            self.team,self.pair=data['team'],data['pair']
            self.forecast=data.get('forecast')
            self.season.reset(data.get('date'))
            self.mail=Mail(self)
            self.seed=(data.get("manufacturing") or {}).get("seed",1997)
            forniture.update(self)
            production.restore(self,data.get('orders',[]))
            production.setup(self,data.get('manufacturing'))
            tecnica.restore(self,data.get('manufacturing') or {})
            prove.restore(self,data.get('manufacturing') or {})
            cantieri.restore(self,data.get("builds",[]))
            partenza.restore(self,data.get("cargo"))
            ricambio.restore(self,data)
            risultati.restore(self,data)
            ricambio.evolve(self)
            forniture.restore(self,data)
            self.supply_start=data.get('supply_start',{})
            if type(self.supply_start)!=dict or any(k not in ('2','11','12') or k not in self.deals
                    or type(v)!=int or not 0<=v<=10**12 for k,v in self.supply_start.items()):
                raise ValueError('Credito forniture')
            self.driver_wait={int(k):v for k,v in data.get('driver_wait',{}).items()}
            if any(not 0<=i<59 or type(v)!=int or not 0<=v<=self.season.today.year*12+13 for i,v in self.driver_wait.items()):
                raise ValueError('Attesa piloti')
            self.driver_deals=data.get('driver_deals',[])
            self.driver_totals=native.driver_roster(self.season.today.year,self.driver_deals)
            self.cash=cash.Cash(self,data.get("cash"),data.get("loans"))
            self.cash.shop=merchandising.Shop(self,data.get("merchandising",[]))
            meccanici.restore(self,data.get('mechanics'))
            if 'morale' in data:
                self.morale=native.departments(data['morale'])
                meccanici.sync_morale(self)
            self.engineers.reset(self,data.get('staff_changes'),data.get('technical_market'))
            mercato_tecnici.events(self.engineers,self)
            self.contracts.load(self,data.get('renewals'))
            self.market=market.Market(self,data.get('market'))
            for role,i,start,end,*_ in self.driver_deals:
                if i in self.pair or (start<=self.season.today.year and i in self.market.owners):
                    raise ValueError('Doppio incarico pilota')
                if role<=2 and self.market.live.get(self.pair[role-1],[])[1:2]!=[i]:
                    raise ValueError('Sedile incompatibile')
            self.market.resolve(self)
            if "next_grid" in data and "retiring" not in data:self.retirement_checked=True
            ricambio.september(self,"retiring" in data)
            self.market.october(self,data.get("next_grid"))
            self.mail.update_contracts(self)
            self.mail.reset(self.season.today,data.get('read_mail'))
            self.production=data['production']
            self.path.touch()
        if index is None:forniture.update(self)
        self.file=self.path.with_name('note.json')
        self.data=native.load(self.file) if self.file.exists() else {}
        self.backup=copy.deepcopy(self.data)
        self.status=""
        self.select(0,0)
        self.finance.reset()
        self.from_finance=False
        self.room=self.track=self.slot=0
        self.reset_gp()
        self.finance.restore(self,self.forecast)
        self.confirm=self.hints=self.editing=False
        self.screen=self.return_to='office'
        if self.cargo and self.cargo['away']:
            self.track=self.cargo['gp']
            if 'wall' in self.cargo:weekend.pitwall(self,'resume_wall')
            elif 'live' in self.cargo:weekend.live(self,True)
            elif weekend.entry(self,self.track):weekend.open_gp(self,self.track)
            else:self.screen='ufficio_gp'

    def reset_gp(self):
        self.champion=-1
        self.places=[0,0]
        self.months=1

    def candidates(self):
        return sorted(self.free.union(self.pairs[self.team])-set(self.pair),key=lambda j:self.drivers[j])

    def at_desk(self):
        return self.screen=='office' and self.room<2 and not self.editing

    def hover(self,x,y):
        if self.at_desk():return self.desk.motion(x,y)
        if not self.editing and self.screen=='drivers':
            for l,t,r,b,op in self.buttons:
                if op[0]=='renew':op=('pick',op[1])
                if l<=x<r and t<=y<b and op in self.driver_ops:
                    pos=self.driver_ops.index(op)
                    if pos!=self.driver_focus:
                        self.driver_focus=pos
                        return True
            return False
        if self.editing or self.screen not in ('home','difficulty'):return False
        for l,t,r,b,(cmd,n) in self.buttons:
            if l<=x<r and t<=y<b:
                if cmd=='level':pos=n
                elif cmd in ('new','continue','load','quit'):pos=['new','continue','load','quit'].index(cmd)
                else:continue
                if self.focus!=pos:
                    self.focus=pos
                    return True
        return False

    def keyboard(self,scan):
        if self.inventory or self.confirm_order:
            if scan==40:return ('order_yes' if self.confirm_order else 'dismiss',0)
            return None
        if self.screen=='pilot' and scan in (79,80,40):
            return ('negotiate',0) if scan==40 else ('browse_driver',1 if scan==79 else -1)
        if self.screen=='drivers' and scan in (30,31):return ('pilot',scan-30)
        if self.screen=='cash' and scan==40:return ('cash_ok',0)
        if scan==65:return ('detail',0)
        if scan==68:return ('full',0)
        if self.at_desk() and self.desk.dialog:return None
        if self.screen in ('office','calendar') and scan==16:return ('mail',0)
        if self.screen=='mail':
            if scan in (81,82):return ('mail_select',self.mail.index+(1 if scan==81 else -1))
            if scan==40:return ('mail_read',0)
            return None
        if self.at_desk() and scan==67:return ('shortcuts',0)
        if self.screen=='calendar':
            if scan in (79,80):return ('browse_month',1 if scan==79 else -1)
            if scan==6:return ('office',0)
            return None
        if self.screen=='engineers' and scan in (79,80):return ('eng_page',1 if scan==79 else -1)
        if self.screen=='office':
            op=native.menu_key(self.screen,scan,0,False)
            if op:return op
            return super().keyboard(scan)
        if self.screen=='shop' and scan in (79,80):return ('shop_turn',1 if scan==79 else -1)
        if self.screen=='sponsors' and scan in (79,80):return ('turn',1 if scan==79 else -1)
        if self.screen in ('factory','home','difficulty'):
            pos=self.department if self.screen=='factory' else self.focus
            return native.menu_key(self.screen,scan,pos,self.saves)
        if self.screen=='market':
            if scan in (79,80):return ('market_page',1 if scan==79 else -1)
            if scan in (30,31):return ('market_slot',scan-30)
        if self.screen=='drivers':
            if scan==16:return ('market',0)
            if scan==40:
                cmd,n=self.driver_ops[self.driver_focus]
                if cmd=='pick' and self.pair[n] in self.contracts.signed:return ('renew',n)
                return cmd,n
            if scan in (43,79,80,81,82):return ('driver_focus',-1 if scan in (80,82) else 1)
        if self.screen=='teams':
            if scan==40:return ('start',0)
            if scan in (79,80,81,82):
                pool=self.pools[self.level]
                return ('choose',pool[(pool.index(self.team)+{79:1,80:-1,81:2,82:-2}[scan])%len(pool)])
        return None

    def back(self):
        if self.screen=="standings":self.screen="calendar";return
        if self.screen=='shop':self.screen='office';return
        if self.screen=="supplier":
            if self.promise_edit is not None:self.promise_edit=None
            else:self.screen="sponsors"
            return
        if self.screen=="treni":self.screen=self.tyre_origin;return True
        if self.screen in partenza.SCREENS:
            if self.screen=='viaggio':self.screen='ufficio_gp'
            elif self.screen!='ufficio_gp':partenza.action(self,'return',0)
            return True
        if self.screen=="weekend":weekend.action(self,'calendar',0);return True
        if self.inventory or self.confirm_order:
            self.inventory=self.confirm_order=False
            return True
        if self.editing:return super().back()
        if self.at_desk() and self.desk.dialog:
            self.action('close_dialog',0)
            return True
        self.desk.reset()
        if self.screen=='staff' and self.crew_edit is not None:
            self.crew_edit=None
            return True
        if self.screen=='engineers':
            if isinstance(self.engineers.offer,list) and self.engineers.request:self.engineers.request=False
            elif self.engineers.offer is not None:self.engineers.offer=None
            elif self.engineers.target is not None:self.engineers.target=None
            else:self.screen=self.engineers.origin
            return True
        if self.screen=='mail':self.screen=self.mail.origin;return True
        if self.screen=='home':return False
        if self.screen=='office':
            if super().back():return True
            self.action('home',0)
        elif self.screen=='teams':self.screen='difficulty';self.focus=self.level
        elif self.screen=='difficulty':self.screen='home';self.focus=0
        elif self.screen=='commitments':self.screen='monthly'
        elif self.screen=='monthly':self.screen='cash'
        elif self.screen=='cash':self.screen=self.cash_origin
        elif self.screen=='sign_sponsor':self.screen='sponsors'
        elif self.screen in ('ledger','staff','sponsors','bank'):self.screen='office'
        elif self.screen=='budget' and self.from_finance:self.action('ledger',0)
        elif self.screen=='market' and self.market.table:market.talks(self,'talk_back',0)
        elif self.screen=='renew':self.screen='details'
        elif self.screen=='offer':self.screen='replace'
        elif self.screen in ('pilot','replace','budget','details','market'):self.screen='drivers'
        elif self.screen in ('drivers','factory','calendar'):self.screen='office'
        else:self.screen='home'
        return True

    def action(self,cmd,n):
        if self.screen=="calendar" and cmd=="new_year":return annata.advance(self,n)
        if self.screen=="calendar" and cmd=="standings":
            self.board=len(self.history)
            self.screen="standings"
            return
        if self.screen=="standings":
            if cmd=="year":self.board=max(0,min(len(self.history),self.board+n))
            elif cmd=="calendar":self.screen="calendar"
            return
        if self.screen=="supplier":return forniture.action(self,cmd,n)
        if self.screen=="sponsors":
            if cmd=="suppliers":return forniture.select(self,forniture.group(self,6)[0])
            if cmd=="sign_sponsor" and n in self.finance.partners:return forniture.select(self,n)
        if self.screen=="treni":return treni.action(self,cmd,n)
        if cmd=="tyres" and self.cargo and self.cargo["away"]:return treni.open_page(self,self.screen)
        if self.screen in partenza.SCREENS:
            if cmd in ('department','inventory') and not self.cargo['away']:
                self.screen='factory';self.department=1 if cmd=='inventory' else n
                self.service_page=None;self.discard_pending=None
                self.inventory=cmd=='inventory'
            elif cmd=='room' and not self.cargo['away']:
                self.room=n;self.screen='office'
            else:partenza.action(self,cmd,n)
            return
        if self.screen=="weekend":return weekend.action(self,cmd,n)
        if not self.editing and (cmd=='departure' or (self.screen=='office' and cmd=='room' and n==2)):
            return partenza.enter(self)
        if self.screen=="calendar" and cmd=="weekend":return weekend.open_gp(self,n)
        if self.screen=='factory' and self.department==1 and not self.editing:
            if self.inventory and (cmd.startswith('service') or cmd in ('discard','discard_yes')):
                import sinistri
                return sinistri.service(self,cmd,n)
            if cmd=='inventory':
                self.service_page=None;self.discard_pending=None;self.inventory=True;return
            if cmd=='dismiss':self.inventory=self.confirm_order=False;return
            if cmd in ('order','order_yes'):production.action(self,cmd);return
            if self.inventory or self.confirm_order:return
            if cmd in ('material','resources','set_resources'):
                if cmd=='material':self.material=max(1,min(5,n))
                else:self.resources=max(0,min(75,n if cmd=='set_resources' else self.resources+n))
                self.store()
                return
        if cmd=='detail':
            self.skin.detail=not self.skin.detail
            return
        self.message=''
        prior=self.desk.dialog
        self.desk.reset()
        if not self.editing and cmd=='shop':
            self.screen='shop'
            return
        if self.screen=='shop' and cmd.startswith('shop_'):return self.cash.shop.action(self,cmd,n)
        if not self.editing and (cmd=='pilot' or self.screen=='pilot'):
            pilot.action(self,cmd,n)
            return
        if not self.editing and self.screen=='office' and cmd=='room' and n==2:
            upcoming=self.season.upcoming()
            if upcoming is not None:self.track=upcoming
        if not self.editing and self.screen=='office' and cmd=='ledger':cmd='cash'
        if self.screen=='monthly' and cmd=='commitments':
            self.screen='commitments'
            return
        if self.screen=='commitments' and cmd=='monthly':
            self.screen='monthly'
            return
        if self.screen=='monthly' and cmd=='cash_back':
            self.screen='cash'
            return
        if self.screen=='cash':
            if cmd=='account_line':
                self.account_line=n if getattr(self,'account_line',-1)!=n else -1
                return
            if cmd=='monthly':
                self.screen='monthly'
                return
            if cmd=='cash_ok':
                self.screen='office'
                return
        if not self.editing and cmd=='cash':
            self.account_line=-1
            self.cash_origin=self.screen
            self.screen='cash'
            return
        if self.screen=='cash' and cmd=='cash_back':
            self.screen=self.cash_origin
            return
        if self.screen=='sponsors' and cmd=='sign_sponsor':
            if not self.cash.sponsor and cash.next_month(self.season.today)<=12 and self.finance.quote(self.team,n):
                self.signing=n
                self.screen='sign_sponsor'
            return
        if self.screen=='sign_sponsor' and cmd=='confirm_sponsor' and n==self.signing:
            self.cash.sign(self,n)
            self.account_line=-1
            self.cash_origin='sponsors'
            self.screen='cash'
            return
        if cmd=='driver_focus':
            self.driver_focus=(self.driver_focus+n)%len(self.driver_ops)
        elif cmd=='shortcuts':
            self.desk.shortcuts=not self.desk.shortcuts
            return
        if cmd in ('phone','help_object','close_dialog'):
            self.desk.dialog=(n if cmd=='help_object' else None if cmd=='close_dialog' else cmd)
            return
        if not self.editing and self.screen=='staff' and cmd.startswith('crew_'):
            return meccanici.action(self,cmd,n)
        if cmd in ('staff','ledger','bank','sponsors','office'):self.crew_edit=None
        if not self.editing and self.screen=='engineers':
            self.engineers.action(self,cmd,n)
            return
        if not self.editing and cmd=='engineers':
            from_morale=self.screen=='staff' and self.crew_edit=='morale'
            self.engineers.open(self,n)
            if from_morale:self.engineers.action(self,'tech_open',0)
            return
        if not self.editing and self.screen=='market':
            self.market.action(self,cmd,n)
            return
        if not self.editing and cmd=='market':
            self.market.open(self,n)
            return
        if not self.editing and self.screen=='mail':
            self.mail.action(self,cmd,n)
            return
        if not self.editing and cmd=='mail':
            self.mail.open(self)
            return
        if not self.editing and self.screen in ('calendar','office') and cmd in ('tick','go_day'):
            if self.season.today in self.season.dates or self.season.today==self.season.end:
                self.season.month=self.season.today.month
                if self.season.today in self.season.dates and not weekend.entry(self,self.season.upcoming()):partenza.enter(self)
                else:self.screen='calendar'
            else:
                self.mail.advance(self,n if cmd=='tick' else 0,direct=True,
                                  target=n if cmd=='go_day' else None)
            return
        if not self.editing and cmd=='calendar':
            self.season.month=self.season.today.month
            self.screen='calendar'
            return
        if self.screen=='calendar' and not self.editing:
            if cmd=='browse_month':self.season.month=max(1,min(12,self.season.month+n))
            elif cmd=='show_gp':self.season.month=self.season.dates[n].month
            elif cmd=='today':self.season.month=self.season.today.month
            elif cmd=='advance':
                self.mail.advance(self,n)
            elif cmd=='view_track':
                self.room=2
                self.track=n
                self.screen='office'
            elif cmd=='office':self.screen='office'
            return
        if self.screen=='renew' and cmd!='details':
            self.contracts.action(self,cmd,n)
            return
        if self.screen in ('drivers','details') and cmd=='renew':
            if self.pair[n] in self.market.live:self.market.open(self,n)
            else:self.contracts.open(self,n)
            return
        if cmd=='department_link':
            self.screen='factory'
            self.department=n
            return
        if cmd=='return':
            self.screen=self.return_to
            return super().action(cmd,n)
        if self.editing:return super().action(cmd,n)
        if cmd=='home':
            if self.screen=='office' and self.data!=self.backup:self.persist()
            annata.restore(self,{})
            self.refresh()
            self.screen='home'
            self.focus=0
        elif cmd.startswith('bank_') or cmd in ('bank','principal','duration','rate','clear_loan','save_forecast','ledger','staff','sponsors','sponsor','sort_by','turn','days','plan','clear_plan','go_budget'):
            self.from_finance=False
            self.finance.action(self,cmd,n)
        elif cmd=='focus':
            self.focus=(self.focus+n)%4
            if self.screen=='home' and not self.saves and self.focus in (1,2):self.focus=3 if n>0 else 0
        elif cmd=='toggle_art':
            self.original=not self.original
            self.rooms=self.skin.original if self.original else self.enhanced
            self.cache=None
        elif cmd=='factory':
            self.screen='factory'
            self.department=0
        elif cmd=='department':
            self.department=n
            if n==5:self.rival_detail=None
            if n==7:self.site_confirm=False;self.site_note=''
            if n==3:prove.wind_action(self,'wind_reset',0)
            if n==6:self.test_result=None;self.test_note=''
        elif self.screen=='factory' and self.department==3 and cmd.startswith('wind_'):
            prove.wind_action(self,cmd,n)
        elif self.screen=='factory' and self.department==6 and cmd.startswith('test_'):
            prove.action(self,cmd,n)
        elif self.screen=='factory' and self.department==7 and cmd.startswith('site_'):
            cantieri.action(self,cmd,n)
        elif cmd=='part':self.part=n
        elif cmd=='vehicle':self.vehicle=n
        elif cmd=='rival_detail' and self.screen=='factory' and self.department==5:
            if -1<=n<12 and n!=self.team:self.rival_detail=None if n==-1 else n
        elif cmd in ('measure','adapt') and self.screen=='factory' and self.department==5:
            i=self.part
            cap=self.rules[1][i]
            if cmd=='adapt':
                self.dimensions[i]=list(map(min,cap,self.proposal[1][i]))
            else:
                j=n//2
                self.dimensions[i][j]=max(1,min(cap[j],self.dimensions[i][j]+(1 if n%2 else -1)))
            self.store()
        elif cmd in ('cycle_unit','mount','unmount') and self.screen=='factory' and self.department==4:
            if cmd=='cycle_unit':
                self.selection[n]=self.selection.get(n,0)+1
            elif cmd=='unmount':
                production.fit(self,n,0)
            else:
                unit=next((x for x in production.warehouse(self) if x.id==n),None)
                if unit:production.fit(self,unit.indice,n)
        elif cmd=='design_axis' and self.screen=='factory' and self.department==2 and 0<=n<130:
            i=self.part
            if not production.pending(self,i):
                axis,value=divmod(n,65)
                self.draft[i][axis]=min(value,64-production.origin_axes(self,i)[axis])
        elif cmd in ('priority','quota') and self.screen=='factory' and self.department==2:
            i=self.part
            if cmd=='priority':self.priority[i]=self.priority[i]%7+1
            elif 0<=n<=109:self.quota[i]=n
        elif cmd=='develop' and self.screen=='factory' and self.department==2:
            prove.upgrade(self,self.part)
        elif cmd=='revision' and self.screen=='factory' and self.department==2:
            if production.latest(self,self.part):
                source=production.source_spec(self,self.part)
                if source:
                    own,rev,grade=source[3]
                    if self.designs[self.part][1]>rev:return
                    if production.begin_design(self,self.part,[own,rev+1,grade]):self.store()
        elif cmd=='base_design' and self.screen=='factory' and self.department==2 and not production.pending(self,self.part):
            self.design_axes[self.part]=[0,0]
            self.draft[self.part]=[0,0]
            self.designs[self.part]=[True,0,1]
            self.store()
        elif cmd=='quantity':
            self.production[self.part]=min(9,max(0,self.production[self.part]+n))
            self.store()
        elif cmd=='factory_note':
            self.select(2,[0,0,2,4,0,2,4][self.department])
            self.return_to='factory'
            self.status=''
            self.editing=True
        elif cmd=='new':self.focus=0;self.screen='difficulty'
        elif cmd=='level':
            self.focus=self.level=n
            self.team=self.pools[n][0]
            self.screen='teams'
        elif cmd=='difficulty':self.screen='difficulty';self.focus=self.level
        elif cmd=='choose':self.team=n
        elif cmd=='start':self.start()
        elif cmd=='load':self.page=0;self.screen='load'
        elif cmd=='continue':self.start(n)
        elif cmd=='page_saves':self.page=n
        elif cmd=='manage' or (cmd=='open' and n==1):self.screen='drivers'
        elif cmd=='office':self.screen='office';self.from_finance=False
        elif cmd in ('details','budget','replace_list'):
            self.screen='replace' if cmd=='replace_list' else cmd
        elif cmd=='reset_gp':self.reset_gp()
        elif cmd=='months':self.months=max(1,min(12,self.months+n))
        elif cmd=='place_gp':
            seat,pos=divmod(n,7)
            if pos and self.places[1-seat]==pos:self.places[1-seat]=0
            self.places[seat]=pos
        elif cmd=='title_gp':self.champion=-1 if self.champion==n else n
        elif cmd=='inspect':
            if n in self.candidates():
                self.proposed=n
                self.screen='offer'
        elif cmd=='swap':
            if self.driver_totals[3]&3:
                self.message='Gerarchia già firmata per la prossima stagione'
                return
            self.reset_gp()
            self.pair.reverse()
            self.store()
            self.message='Ordine salvato'
        elif cmd=='profile':
            self.return_to='drivers'
            self.editing=True
            self.select(1,self.pair[n])
            self.status=''
        elif cmd=='pick':
            if self.pair[n] in self.market.live:
                self.market.open(self,n)
                return
            if self.pair[n] in self.contracts.signed:
                self.message='Rinnovo firmato per questo pilota'
                return
            self.screen='replace'
            self.slot=n
        elif cmd=='replace':
            if n in self.retiring or self.market.destination(n) is not None or n not in self.candidates() or self.market.taken(n) or self.pair[self.slot] in self.market.live:return
            self.reset_gp()
            if self.pair[self.slot] in self.contracts.signed:return
            self.pair[self.slot]=n
            self.mail.update_contracts(self)
            self.store()
            self.screen='drivers'
            self.message='Formazione salvata'
        elif self.screen=='office':
            self.return_to='office'
            super().action(cmd,n)

    def render(self,W,H):
        if self.editing:return super().render(W,H)
        self.buttons=[]
        if self.screen=='cash':return balance.draw(self,W,H)
        if self.screen=='mail':return draw_mail(self,W,H)
        if self.screen=="treni":return treni.draw(self,W,H)
        if self.screen in partenza.SCREENS:return partenza.draw(self,W,H)
        if self.screen=="weekend":return weekend.draw(self,W,H)
        if self.screen=='calendar':return draw_calendar(self,W,H)
        if self.screen=='factory' and self.department==1:return production.draw(self.skin,self,W,H)
        if self.screen=='factory':return self.skin.factory(self,W,H,VERSION)
        u=min(W/1440,H/810)
        ox,oy=(W-1440*u)/2,(H-810*u)/2
        if self.screen=='office':
            out=super().render(W,H)
            if self.room==2:return out
            ox=oy=0
        else:
            if self.screen in ('home','difficulty'):
                return self.skin.front(self,W,H,VERSION)
            out=self.skin.wide(W,H) if self.screen in ('teams','drivers','replace','load','pilot') else self.skin.background(W,H,self.screen!='load')
        d=ImageDraw.Draw(out)
        def xy(x,y):return round(ox+x*u),round(oy+y*u)
        def rect(x,y,w,h):return (*xy(x,y),*xy(x+w,y+h))
        def txt(x,y,t,size=24,color='white',width=1000,anchor='lm'):
            f=max(6,round(size*u))
            while f>6 and face(f).getlength(t)>width*u:f-=1
            d.text(xy(x,y),t,font=face(f),fill=color,anchor=anchor,stroke_width=max(1,round(u)),stroke_fill='#111111')
        def btn(x,y,w,h,title,cmd,n=0,active=False,sz=22):
            box=rect(x,y,w,h)
            if self.screen in ('office','ledger','staff','sponsors','bank','load','details','engineers','market','renew','budget','offer'):
                from classic import menu_bar
                im=menu_bar(box[2]-box[0],box[3]-box[1],active,False)
                out.paste(im,box[:2],im)
            else:self.skin.bar(out,box,active)
            from classic import italic
            f=max(6,round(sz*u))
            while f>6 and italic(f).getlength(title)>(w-26)*u:f-=1
            d.text(xy(x+w/2,y+h/2),title,font=italic(f),anchor='mm',fill='white',
                   stroke_width=max(1,round(u)),stroke_fill='#290a43')
            self.buttons.append((*box,(cmd,n)))
        if self.screen=='shop':merchandising.draw(self,btn,txt,d,rect,out);return out
        if self.screen=='standings':annata.draw(self,btn,txt,d,rect);return out
        if self.screen=="supplier":forniture.draw(self,btn,txt,d,rect,out);return out
        if self.screen=='office':
            if self.desk.dialog:
                self.desk.popup(self,out)
                return out
            office_clock(self,out)
            alert=race_alert(self)
            if alert:
                btn(440,79 if self.desk.shortcuts else 14,500,47,alert,'departure' if self.season.upcoming() is not None else 'calendar',active=True,sz=21)
            if not self.desk.shortcuts:
                unread=self.mail.count(self.season.today)
                btn(970,14,219,47,f'Messaggi  ({unread})','mail',active=bool(unread),sz=20)
                btn(1202,14,220,47,'Calendario','calendar',sz=20)
                return out
            from classic import italic
            tools=[('Menu','home'),(self.teams[self.team]+'   /   Piloti','manage'),
                   ('Fabbrica','factory'),('Usa Wide' if self.original else 'Usa originale','toggle_art'),
                   ('Sponsor','sponsors'),('Bilancio','ledger'),(f'Posta ({self.mail.count(self.season.today)})','mail')]
            font=italic(max(7,round(19*u)))
            widths=[font.getlength(label)/u+58 for label,_ in tools]
            gap=12
            available=1440-2*18-gap*(len(tools)-1)
            extra=(available-sum(widths))/len(tools)
            x=18
            for (label,cmd),width in zip(tools,widths):
                w=width+extra if extra>=0 else width*available/sum(widths)
                btn(x,14,w,48,label,cmd,active=cmd=='manage',sz=19)
                x+=w+gap
            return out
        titles={'commitments':'Impegni contrattuali','monthly':'Movimenti di cassa','sign_sponsor':'Contratto sponsor','pilot':'Pilota','engineers':'Ingegneri','market':f'Mercato piloti  /  {self.season.today.year+1}','renew':'Rinnovo pilota','bank':'Banca e finanziamenti','ledger':'Bilancio preventivo','staff':'Personale tecnico','sponsors':'Sponsorizzazioni','budget':'Costi piloti','details':'Contratti e attributi','offer':'Confronto piloti','teams':'Scegli la scuderia','drivers':'Gestione piloti','replace':'Scegli un sostituto','load':'Carica partita'}
        if self.screen in ('ledger','staff','sponsors','bank'):
            self.skin.panel(out,rect(47,38,1346,114))
            txt(68,65,f'F1 MANAGER    /    {self.season.today.year}     •     '+self.teams[self.team].upper(),18,'#ffcd68')
            btn(592,66,226,52,'Bilancio','cash',sz=20)
            btn(840,66,300,52,'Preventivo salvato' if self.message=='saved' else 'Salva preventivo','save_forecast',sz=20)
        else:txt(62,49,f'F1 MANAGER    /    STAGIONE {self.season.today.year}',18,'#fff0c4')
        from classic import italic
        d.text(xy(60,111),titles[self.screen].upper(),font=italic(max(7,round(38*u))),anchor='lm',
               fill='#ffca62',stroke_width=max(1,round(1.5*u)),stroke_fill='#170c21')
        d.rectangle(rect(60,160,1320,2),fill='#485561')
        if self.screen in ('ledger','staff','sponsors','bank'):
            draw_finance(self,btn,txt,d,rect,out)
        if self.screen=='engineers':engineers.draw(self,btn,txt,d,rect,out)
        if self.screen in ('monthly','sign_sponsor','commitments'):cash.draw(self,btn,txt,d,rect,out)
        if self.screen=='pilot':pilot.draw(self,btn,txt,d,rect,out)
        if self.screen=='market':market.draw(self,btn,txt,d,rect,out)
        if self.screen=='renew':contracts.draw(self,btn,txt,d,rect,out)
        if self.screen in ('budget','details','offer'):
            panel(self,btn,txt,d,rect,out)
        if self.screen in ('teams','drivers','replace'):
            from classic import menu_bar
            def racebtn(x,y,w,h,title,cmd,n=0,active=False,sz=22):
                l,t,r,b=rect(x,y,w,h)
                if self.screen=='drivers':active=('pick' if cmd=='renew' else cmd,n)==self.driver_ops[self.driver_focus]
                im=menu_bar(r-l,b-t,active,False)
                out.paste(im,(l,t),im)
                from classic import italic
                f=max(6,round(sz*u))
                while f>6 and italic(f).getlength(title)>(w-40)*u:f-=1
                d.text(((l+r)//2,(t+b)//2),title,font=italic(f),anchor='mm',
                       fill='#fff6ce' if active else '#f1e6ff',stroke_width=max(1,round(u)),stroke_fill='#201031')
                self.buttons.append((l,t,r,b,(cmd,n)))
            btn=racebtn
            def picture(im,x,y,w,h):
                l,t,r,b=rect(x,y,w,h)
                thumb=self.skin.illustration(im,(r-l,b-t))
                out.paste(thumb,((l+r-thumb.width)//2,(t+b-thumb.height)//2),thumb if thumb.mode=='RGBA' else None)
            def stats(i,x,y,width,step):
                a=self.eco.drivers[i]
                for j,(label,value) in enumerate([('Talento',a.talent),('Esperienza',a.experience),('Forma',a.form),('Concentrazione',a.focus)]):
                    v=y+j*step
                    txt(x,v,label,18,'#e1dded',145)
                    d.rectangle(rect(x+156,v-5,width-214,10),fill='#473d59')
                    if value>0:d.rectangle(rect(x+156,v-5,(width-214)*min(100,value)/100,10),fill='#f8b545')
                    txt(x+width,v,str(value),19,'#fff7dd',46,'rm')
        if self.screen=='teams':
            for j,i in enumerate(self.pools[self.level]):
                btn(60+316*(j%2),190+55*(j//2),302,48,self.teams[i],'choose',i,i==self.team)
            if self.level<3:
                txt(60,546,['Squadra di punta','Squadra media','Squadra debole'][self.level],30,ORANGE)
                txt(60,602,['Obiettivo · Titolo mondiale','Obiettivo · Terzo posto','Obiettivo · Un punto'][self.level],22)
            self.skin.panel(out,rect(730,187,650,478))
            picture(self.skin.badges[self.team],754,206,142,102)
            txt(752,351,self.teams[self.team],35,ORANGE,274)
            picture(self.skin.car,1020,204,330,138)
            txt(1185,359,'MONOPOSTO DI RIFERIMENTO',14,MUTED,331,'mm')
            for k,idx in enumerate(self.pairs[self.team]):
                y=392+k*102
                self.skin.portrait(out,idx,rect(752,y,88,88))
                txt(860,y+22,self.drivers[idx],27,width=493)
                a=self.eco.drivers[idx]
                txt(860,y+62,f'Talento  {a.talent}     Forma  {a.form}     Esperienza  {a.experience}',18,'#ffcf83',487)
            txt(752,625,'Quota mensile piloti',21,MUTED)
            txt(1352,625,money(sum(self.eco.drivers[i].installment for i in self.pairs[self.team])),23,anchor='rm')
            btn(730,683,650,66,'Inizia la carriera   ›','start',active=True,sz=25)
        if self.screen=='drivers':
            picture(self.skin.badges[self.team],60,173,100,72)
            txt(180,209,self.teams[self.team],36,ORANGE,560)
            txt(1378,209,self.message,20,MUTED,580,'rm')
            for k,i in enumerate(self.pair):
                x=60+k*670
                self.skin.panel(out,rect(x,259,646,341))
                self.skin.portrait(out,i,rect(x+22,281,165,165))
                txt(x+206,295,'RITIRO ANNUNCIATO' if i in self.retiring else 'PILOTA  0'+str(k+1),17,ORANGE)
                txt(x+206,332,self.drivers[i],30,width=410)
                stats(i,x+206,370,413,31)
                txt(x+22,497,'Ingaggio annuo',19,MUTED)
                txt(x+621,497,money(self.eco.drivers[i].annual),22,anchor='rm')
                btn(x+24,528,137,54,'Note','profile',k)
                btn(x+170,528,107,54,'Scheda','pilot',k,sz=18)
                if i in self.market.live:btn(x+286,528,336,54,f'Offerta {self.season.today.year+1}','pick',k)
                elif i in self.contracts.signed:btn(x+286,528,336,54,'Rinnovo firmato','renew',k)
                else:btn(x+286,528,336,54,'Sostituisci','pick',k)
            btn(60,624,430,64,'Scambia i piloti','swap',active=True)
            btn(520,624,430,64,'Contratti e attributi','details')
            btn(980,624,396,64,'Simula costi','budget')
            txt(62,743,'Le modifiche alla formazione si salvano automaticamente.',18,MUTED)
            btn(976,712,400,58,f'Mercato {self.season.today.year+1}','market')
        if self.screen=='replace':
            txt(60,202,'Al posto di '+self.drivers[self.pair[self.slot]]+'   ·   Seleziona per confrontare',22,MUTED)
            for j,i in enumerate(i for i in self.candidates() if i not in self.retiring and self.market.destination(i) is None and not self.market.taken(i)):
                btn(60+445*(j%3),245+66*(j//3),425,55,self.drivers[i],'inspect',i)
        if self.screen=='load':
            total=len(self.saves)
            txt(62,190,'STAGIONE  /  FILE',16,ORANGE)
            txt(375,190,'SCUDERIA',16,ORANGE)
            txt(674,190,'PILOTA 1',16,ORANGE)
            txt(997,190,'PILOTA 2',16,ORANGE)
            for j in range(self.page*7,min(total,self.page*7+7)):
                stamp,path,team,pair=self.saves[j]
                y=211+(j%7)*69
                self.skin.panel(out,rect(60,y,1318,63))
                txt(78,y+19,self.save_dates[path].strftime('%d/%m/%Y'),19,ORANGE,width=200)
                txt(78,y+45,time.strftime('%d/%m/%Y   %H:%M',time.localtime(stamp/1e9)),15,width=200)
                l,t,r,b=rect(292,y+6,71,51)
                badge=self.skin.illustration(self.skin.badges[team],(r-l,b-t))
                out.paste(badge,(l,t))
                txt(375,y+32,self.teams[team],22,ORANGE,274)
                for k,idx in enumerate(pair):
                    x=674+323*k
                    self.skin.portrait(out,idx,rect(x,y+7,49,49))
                    txt(x+62,y+32,self.drivers[idx],19,width=246)
                txt(1348,y+30,'›',31,ORANGE,30,'mm')
                self.buttons.append((*rect(60,y,1318,63),('continue',j)))
            if total:
                txt(62,741,f'Pagina {self.page+1} di {(total+6)//7}    /    Carriere salvate  {total}',20)
            else:txt(720,405,'Nessuna carriera salvata',28,anchor='mm')
            if self.page:btn(765,713,280,56,'Precedenti','page_saves',self.page-1)
            if total>(self.page+1)*7:btn(1065,713,310,56,'Successive','page_saves',self.page+1)
        target={'commitments':'monthly','monthly':'cash_back','sign_sponsor':'sponsors','pilot':'manage','engineers':'engineer_back','market':'manage','renew':'details','bank':'office','ledger':'office','staff':'office','sponsors':'office','teams':'difficulty','offer':'replace_list','details':'manage','budget':'ledger' if self.from_finance else 'manage','replace':'manage','drivers':'office'}.get(self.screen,'home')
        btn(1170,57,207,64,'‹  Indietro',target)
        return out

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('iso',type=Path)
    p.add_argument('--size',default='1280x720')
    args=p.parse_args()
    base=Path(os.getenv('XDG_DATA_HOME') or Path.home()/'.local/share')/'f1man'
    app=Career(args.iso,base)
    from window import run
    run(app,*map(int,args.size.split('x')))
