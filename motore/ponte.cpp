#include "ponte.hpp"
#include "reparti.hpp"
namespace officina {
Anteprima316 ricostruisci(int oggi,const vector<Ordine316>& ordini){
 check(oggi>=1&&oggi<=3000000,"Data carriera");
 constexpr int tipi[]={2,3,14,16,15,11,13,12,6};
 Anteprima316 risultato;
 int libero=1;
 for(const auto& o:ordini){
  check(o.indice>=0&&o.indice<9&&o.giorno>=libero&&o.giorno<=oggi&&
   o.quantita>=1&&o.quantita<=99&&o.prezzo>0&&o.prezzo<=100000000&&
   o.intervallo>=1&&o.intervallo<=365,"Ordine non valido o sovrapposto");
  libero=o.giorno+o.quantita*o.intervallo;
  check(libero<=3000000,"Consegna fuori calendario");
  if(o.specifica){
   auto p=*o.specifica;
   check(p.materiale>=1&&p.materiale<=5&&p.risorse>=0&&p.risorse<=75&&
    p.qualita>=1&&p.qualita<=5&&p.revisione>=0&&p.stelle>=1&&p.stelle<=5,"Specifica non valida");
  }
  for(int n=1;n<=o.quantita;n++){
   int giorno=o.giorno+n*o.intervallo,tipo=tipi[o.indice];
   int id=int(risultato.unita.size())+1;
   risultato.unita.push_back({id,tipo,giorno,o.prezzo,o.specifica});
   if(giorno>oggi)continue;
   int q=o.specifica?o.specifica->qualita:0;
   risultato.sede.registra(id,{tipo,0,100,o.prezzo,Luogo::sede,0,14,0,q,q?durataIniziale(tipo,q):0});
   ++risultato.consegnati;
   if(!q)++risultato.senzaSpecifica;
  }
 }
 return risultato;
}
}

// Ordini di undici interi, risultati di sette interi per esemplare.
extern "C" int inventario317(int oggi,const int* righe,int n,int* out,int capacita) noexcept {
 using namespace officina;
 if(n<0||n>65535||!out||(n&&!righe))return -1;
 try {
  vector<Ordine316> ordini;
  for(int i=0;i<n;++i){
   const int* v=righe+11*i;
   Ordine316 o{v[0],v[1],v[2],v[3],v[4],nullopt};
   if(v[5])o.specifica=Specifica316{v[5],v[6],v[7],bool(v[8]),v[9],v[10]};
   ordini.push_back(o);
  }
  auto stato=ricostruisci(oggi,ordini);
  if(capacita<int(stato.unita.size()))return -1;
  for(auto& u:stato.unita){
   auto p=out+7*(u.id-1);
   p[0]=u.id;p[1]=u.tipo;p[2]=u.consegna;p[3]=u.prezzo;
   bool presente=stato.sede.presente(u.id);
   p[4]=presente;p[5]=presente?stato.sede.leggi(u.id).qualita:0;
   p[6]=presente?stato.sede.leggi(u.id).durata:0;
  }
  return int(stato.unita.size());
 }catch(...){return -1;}
}

#include "garage.hpp"
extern "C" int garage320(const int* tipi,int n,int* montati,int autoId,int tipo,int id,int* out) noexcept {
    officina::Garage g;
    if(!out || !g.carica(tipi,n,montati)) return -1;
    if(autoId!=-1 && !g.cambia(montati,autoId,tipo,id)) return 0;
    std::copy(g.scorte.begin(),g.scorte.end(),out);
    std::copy_n(g.liberi.begin()+1,n,out+officina::componenti);
    return 1;
}

// Tabelle estratte in fase di compilazione. Nessun codice DOS viene eseguito.
extern "C" int tecnica353(const char* dati,int n,unsigned seme,int mesi,int team,int anni,
                          const int* livelli,int* limiti,float* rivali,int storico,
                          const int* mesiLivello,int* impatto,int* investimenti) noexcept {
 using namespace officina;
 if(!investimenti||!mesiLivello||!impatto||storico<0||storico>anni||!dati||n!=1092||!livelli||!limiti||!rivali||mesi<0||mesi>12||team<0||team>=19)return -1;
 try {
  Bytes b(2128586,0);
  const char* extra=dati+960;
  for(int p:{0xcc40,0xcf30,0xcfa0,0xd00c,0xf410,0xf460,0xf4b0}){
   int len=p==0xcf30?112:p==0xcc40?68:p>=0xf410?52:108;
   b.replace(0x1ee600+p,len,dati,len);dati+=len;
  }
  b.replace(0x1ee600+0xf410+52,28,extra,28);
  b.replace(0x1ee600+0xf460+52,28,extra+28,28);
  Bytes masse(extra+56,19*4);
  Regolamento reg(b);
  Sequenza annuale{seme};
  check(anni>=0&&anni<=8002,"Anno");
  Scorte vuote;
  // Prima del 1997 o della prima stagione registrata non ci sono dati mensili.
  for(int j=0;j<anni-storico;j++){reg.prepara(annuale);reg.chiudi(vuote);}
  // Limite provvisorio sulla scala 1..100 della galleria. Evita che le
  // penalità moltiplicative rendano inutilizzabili le carriere lunghe.
  auto limita=[](TecnicaIA& t){
   t.carico=std::clamp(t.carico,1.f,100.f);
   t.resistenza=std::clamp(t.resistenza,1.f,100.f);
  };
  ReazioneIA sviluppo;
  std::array<SviluppoIA::Reparto,19> reparti{};
  std::array<Sequenza,19> rng{};
  std::vector<int> ordine;
  for(int i=0;i<19;i++){
   int livello=livelli[i];
   check(livello>=1&&livello<=9,"Livello");
   rng[i].stato=seme^(0x9e3779b9u*unsigned(i+1));
   auto t=TecnicaIA::iniziale(b,i+1,livello,rng[i].estrai(40,70));
   int serie=int(le(masse,4*i));
   check(serie>=400000&&serie<=800000&&t.carico>0&&t.carico<=100&&t.resistenza>0&&t.resistenza<=100,"Dati di serie");
   reparti[i]={livello,serie};
   sviluppo.dati[i+1]=t;
   if(i<12)ordine.push_back(i+1);
  }
  std::array<int,19> cicli{};
  std::array<SviluppoIA::Registro,19> registro{};
  std::fill_n(impatto,19,0);
  for(int anno=0;anno<=storico;anno++){
   reg.prepara(annuale);
   int minimo=reg.attuali().minimo,tetto=SviluppoIA{}.tetto(b,reg.attuali());
   cicli.fill(0);
   registro={};
   for(int id:ordine)if(id!=team+1)registro[id-1].inizio=sviluppo.dati.at(id).residuo;
   for(auto& r:reparti)r.massa=std::max(r.massa,minimo);
   for(int m=0;m<(anno==storico?mesi:12);m++){
    for(int id:ordine){
     int i=id-1;
     int livello=*mesiLivello++;
     if(i==team)continue;
     auto& r=reparti[i];
     r.livello=livello;
     check(r.livello>=1&&r.livello<=9,"Livello mensile");
     cicli[i]+=SviluppoIA::ciclo(sviluppo.dati.at(id),r,minimo,tetto,rng[i],&registro[i])>0;
     limita(sviluppo.dati.at(id));
    }
   }
   if(anno==storico)break;
   // F62F4: la reazione usa una copia della sequenza per non modificare
   // i regolamenti già annunciati. Non si penalizza la vettura del giocatore.
   ReazioneIA reazione;
   for(int id:ordine)if(id!=team+1)reazione.dati[id]=sviluppo.dati.at(id);
   auto sorteggio=annuale;
   reazione.applica(reg.attuali(),reg.proposta(),ordine,sorteggio);
   std::fill_n(impatto,19,0);
   for(auto [id,t]:reazione.dati){
    limita(t);
    sviluppo.dati.at(id)=t;
    auto esito=reazione.esiti[id];
    impatto[id-1]=esito.forte?-esito.k:esito.k;
   }
   reg.chiudi(vuote);
  }
  for(auto norma:{reg.attuali(),reg.proposta()}){
   *limiti++=norma.minimo;
   for(int tipo:{2,3,14,16,15,11,13,12,6})
    for(int v:norma.limiti.at(tipo))*limiti++=v;
  }
  for(int i=0;i<19;i++){
   auto& t=sviluppo.dati.at(i+1);
   check(std::isfinite(t.resistenza)&&std::isfinite(t.carico),"Profilo non finito");
   const auto& l=registro[i];
   int saldo=l.inizio+l.ricarica-l.quota;
   if(i<12&&i!=team)check(saldo==t.residuo,"Saldo sviluppo");
   check(l.quota==l.massa+l.carico+l.rischio+l.resistenza+l.avanzo,"Quota sviluppo");
   for(int v:{l.inizio,l.ricarica,l.quota,saldo,l.massa,l.carico,l.rischio,l.resistenza,l.avanzo})*investimenti++=v;
   for(float v:{reparti[i].massa/1000.f,t.carico,t.resistenza,float(cicli[i])})*rivali++=v;
  }
  return 0;
 }catch(...){return -1;}
}

namespace officina {
// I GP salvano un intero per parte. I valori da -10 in su sono le vecchie
// specifiche. Le nuove conservano tre indici, il cursore massa e la qualità.
static constexpr int offset350=100;
static constexpr int range350=101*101*101*81*16;
static constexpr int types350[]={2,3,14,16,15,11,13,12,6};

static Versioni::Assi profile350(const int* axes){
 check(axes,"Progetto mancante");
 Versioni::Assi v{axes[0],axes[1],axes[2],axes[3]};
 for(int i=0;i<4;i++)check(v[i]>=0&&v[i]<=(i==3?80:160),"Profilo");
 return v;
}

extern "C" int evolve350(int index,const int* axes,int level,int points,int used,
                         int priority,int quota,int* out) noexcept {
 try {
  if(index<0||index>=9||!out||used>points)return 0;
  auto base=profile350(axes);
  int type=types350[index];
  auto r=Versioni::genera(base,type,level,points,used,priority,quota,160,160);
  if(!r.nuova)return 0;
  std::copy(r.assi.begin(),r.assi.end(),out);
  out[4]=r.usati;out[5]=r.costo;
  out[6]=Versioni::massa(type,base[3]);
  out[7]=Versioni::massa(type,r.assi[3]);
  return 1;
 }catch(...){return 0;}
}

extern "C" int profile_code350(const int* axes,int q,int drag) noexcept {
 try {
  auto v=profile350(axes);
  if(q<0||q>15||drag<0||drag>20)return 0;
  auto p=Versioni::parametri(v,2200);
  int a=std::min(100,p.p50+q),b=std::min(100,p.p5c+q);
  int d=std::max(0,p.p58-q);
  d=std::min(d,std::max(a/2,d-drag));
  return -offset350-((((a*101+b)*101+d)*81+v[3])*16+q);
 }catch(...){return 0;}
}

static Elemento decode350(int code,int type){
 check(code<=-offset350&&code>-offset350-range350,"Codice progetto");
 int n=-code-offset350,q=n%16;n/=16;
 int weight=n%81;n/=81;
 int drag=n%101;n/=101;
 return {Versioni::massa(type,weight)-35*q,{n/101,drag,n%101,2200}};
}

extern "C" int mass350(int index,int code) noexcept {
 if(index<0||index>=9)return -1;
 try {
  int type=types350[index];
  if(code<=-offset350)return decode350(code,type).grammi;
  return Versioni::massa(type,80)-35*(code%32);
 }catch(...){return -1;}
}

static auto componenti346(const int* bonus){
  DatiAuto autoTest;autoTest.regolazione=12;
  int delta=0,i=0;
  for(int tipo:{2,3,14,16,15,11,13,12,6}){
   // Nei vecchi salvataggi il punteggio era compreso fra -10 e 15.
   int code=bonus[i++];
   if(code<=-offset350){
    auto part=decode350(code,tipo);
    autoTest.parti[tipo]=part;
    delta+=part.grammi-Versioni::massa(tipo,80);
    continue;
   }
   int axes=code/1024;
   code%=1024;
   int x=axes%65,y=axes/65;
   check(axes>=0&&y<=64,"Assi progetto");
   int drag=code>=32?code/32:0,q=code-32*drag;
   check(q>=-10&&q<=15&&drag<=20,"Qualita");
   // La base storica rimane approssimata. Un passo vale 100/160.
   int first=std::min(100,60+q+x*100/160);
   int second=std::min(100,60+q+y*100/160);
   autoTest.parti[tipo]=Elemento{Versioni::massa(tipo,80)-35*q,{first,drag?std::min(50-q,std::max(first/2,50-q-drag)):50-q,second,2200}};
   delta-=35*q;
  }
  return std::make_pair(autoTest,delta);
}
// Il profilo di scuderia si riferisce alla vettura di serie. Si applicano
// solo gli scarti dei pezzi e delle ali rispetto al riferimento 30/30.
static Lettura lettura351(const Galleria& g,const Risultato& r,int a,int b,const int* profile){
 auto l=g.prova(r,a,b);
 if(!profile[0])return l; // GP avviato prima della 0.3.51
 check(profile[0]>=400000&&profile[0]<=800000&&profile[1]>0&&profile[1]<=100000&&
       profile[2]>0&&profile[2]<=200000,"Profilo scuderia");
 static const Risultato serie=[](){int zero[9]{};return calcola(componenti346(zero).first);}();
 auto ref=g.prova(serie,30,30);
 l.carico=std::clamp(profile[1]/1000.f+(l.carico-ref.carico),0.f,100.f);
 l.resistenza=std::max(0.f,profile[2]/1000.f+(l.resistenza-ref.resistenza));
 l.graficoResistenza=int(std::min(l.resistenza,100.f)*1000);
 return l;
}

static auto prepara325(const Bytes& b,const Circuito& c,const Bytes& m,const Bytes& f,const Bytes& t,
                       int team,int driver,const int* setup,const int* bonus,const int* profile){
  int off=driver*568,k=team*1212,id=driver+1;
  Motore mot(m,int(le(t,k+68))-1,le(t,k+336));
  auto [autoTest,delta]=componenti346(bonus);
  auto r=calcola(autoTest);
  auto lettura=lettura351(Galleria(b),r,setup[0],setup[1],profile);
  int massa=(profile[0]?profile[0]:int(le(t,k+332)))+1000*int(le(f,off+116))+delta;
  Dinamica x(c,mot,le(f,off+168),le(f,off+176),le(f,off+196),massa);
  x.impostaLettura(lettura,r.indice30,setup[0],setup[1]);
  x.gomme={setup[3],setup[4],0,setup[3]==5};
  x.condizioni=Condizioni{Rendimento::leggi(f,id),setup[2],30,setup[5]!=0};
  return std::make_tuple(x,lettura,massa);
}
}
// Prova isolata. I nove punteggi relativi sono una calibrazione provvisoria.
static constexpr int giriCollaudo=3;

// Un treno per l'uscita. Tariffa per giro mutuata dalla trasferta GP.
// Stessa durata convenzionale del motore usata a fine gara.
extern "C" int collaudo359(int metri,int prezzo,int uso,int* out) noexcept {
 if(!out||metri<=0||metri>100000||prezzo<0||uso<0||uso>100)return -1;
 out[0]=prezzo;
 out[1]=giriCollaudo*200;
 out[2]=min(100,uso+max(1,int(round(giriCollaudo*metri/6000.0))));
 return 0;
}

extern "C" int prova351(const char* data,int n,int team,int driver,int gp,
                        const int* setup,const int* bonus,double* out) noexcept {
 using namespace officina;
 if(!data||n!=94944||!setup||!bonus||!out||team<0||team>=19||driver<0||driver>=59||gp<0||gp>=17)return -1;
 try {
  Bytes b(2128586,0),d(156496*17,0);
  for(int p:{0xf594,0x4728,0x4774,0x4760,0x4754,0xc340}){
   int len=p==0xc340?24:8;b.replace(0x1ee600+p,len,data,len);data+=len;
  }
  d.replace(gp*156496,300,data+300*gp,300);data+=5100;
  Bytes m(data,33240),f(data+33240,59*568),t(data+33240+59*568,19*1212);
  Circuito c(d,gp);
  auto [x,lettura,massa]=prepara325(b,c,m,f,t,team,driver,setup,bonus,bonus+9);
  int id=driver+1;
  Griglia gr;gr.posti.push_back({{id},90000,1,1,true});
  map<int,Piano> piano;piano[id].riserva=500000;
  map<int,Dinamica> test;test.emplace(id,x);
  Crono sessione(gr,c,giriCollaudo,piano,move(test),Pneumatici(b),gp+1);
  while(!sessione.stato().finita()&&sessione.ora()<200000)sessione.aggiorna();
  auto& r=sessione.dati(id);
  check(sessione.stato().finita()&&r.migliore>0,"Giro incompleto");
  out[0]=r.migliore/100;out[1]=lettura.carico;out[2]=lettura.resistenza;
  out[3]=r.gomme.condizione;out[4]=massa/1000.;out[5]=r.arrivo/100;
  return 0;
 }catch(...){return -1;}
}

// Riga: squadra, pilota, 6 regolazioni, 9 punteggi, soste, tempo qualifica in ms.
extern "C" int durata_miscela372(int metri,int valore) noexcept {
 return officina::durataMiscela(metri,valore);
}

extern "C" int danni332(unsigned seed,const int* tipi,int* condizioni) noexcept {
 using namespace officina;
 if(!tipi||!condizioni)return -1;
 Eventi e{};
 Vettura v{};
 for(int i=0;i<8;i++){
  if(tipi[i]<1||tipi[i]>16||condizioni[i]<0||condizioni[i]>100)return -1;
  e.parziali[i]=tipi[i];
  v[tipi[i]].residuo=condizioni[i];
 }
 Sequenza rng{seed};
 int colpi=e.danni(v,rng);
 for(int i=0;i<8;i++)condizioni[i]=v[tipi[i]].indicatore();
 return colpi;
}

extern "C" int clima368(const char* data,int n,int gp,unsigned seed,int* out) noexcept {
 using namespace officina;
 if(!data||n!=176||gp<0||gp>=17||!out)return 0;
 try{
  Bytes b(2128586,0),d(156496*17,0);
  b.replace(0x1ee600+0xfc20,108,data,108);
  d.replace(gp*156496+156476,4,data+108+gp*4,4);
  Sequenza rng{seed};
  auto m=Meteo::granPremio(b,d,gp+1,rng);
  for(int i=0;i<112;i++){
   int stato=m.aggiorna(i,rng);
   auto v=m.leggi(i);
   *out++=stato;*out++=m.aria[i];*out++=v.pista;*out++=v.umidita;
   *out++=stato==3?v.intensita:0;
  }
  return 1;
 }catch(...){return 0;}
}

extern "C" int weekend375(const char* data,int n,int gp,int fase,unsigned seed,
                           const int* rows,int* out,int* tyres,const int* stint,int* fuel,int* monitor,const int* clima,int baseMs,const int* gears,const int* mix,const int* brakes,const int* changes) noexcept {
 using namespace officina;
 if(!data||n!=94944||gp<0||gp>=17||fase<0||fase>2||!rows||!out)return -1;
 try {
  Bytes b(2128586,0),d(156496*17,0);
  for(int p:{0xf594,0x4728,0x4774,0x4760,0x4754,0xc340}){
   int len=p==0xc340?24:8;b.replace(0x1ee600+p,len,data,len);data+=len;
  }
  d.replace(gp*156496,300,data+300*gp,300);data+=5100;
  Bytes m(data,33240),f(data+33240,59*568),t(data+33240+59*568,19*1212);
  Circuito c(d,gp);
  int laps=le(d,gp*156496+272);
  check(laps>5&&laps<=200,"Giri");
  Pneumatici gomme(b);
  vector<RigaGP> elenco;
  map<int,Dinamica> autoD;
  map<int,Piano> piani;
  map<int,int> tempi;
  Sequenza pericoli{seed^0x372aeb91u};
  // Il programma degli avversari resta stabile fra le uscite della squadra.
  vector<pair<int,int>> passaggi;
  auto camp=[&](int ms){return Meteo::indice(0x317040+(baseMs+ms)/10);};
  auto piove=[&](int ms){return clima[5*camp(ms)]==3;};
  map<int,int> ruoliIA;
  int limite=monitor&&monitor[197]?monitor[197]:7200000;
  constexpr int stride=22;
  for(int j=0;j<24;j++)elenco.push_back({rows[stride*j+1]+1});
  for(int indice=0;indice<24;indice++){
   int i=fase<2?(indice+2)%24:indice;
   auto row=rows+stride*i;
   int team=row[0],driver=row[1],id=driver+1;
   check(team>=0&&team<19&&driver>=0&&driver<59,"Iscritto");

   auto [x,lettura,massa]=prepara325(b,c,m,f,t,team,driver,row+2,row+8,row+19);
   if(gears && i<2){
    array<int,5> cambio{};
    for(int j=0;j<5;j++){
     cambio[j]=gears[5*i+j];
     check(cambio[j]>(j?cambio[j-1]:0) && cambio[j]<=65,"Cambio");
    }
    x.corr.fasce=rapporti(cambio);
   }
   float forzaPilota=x.profilo.campo54;
   if(brakes&&i<2)x.bilancia(brakes[i],forzaPilota);
   // Due sequenze di coppie (ms dalla partenza, posizione), precedute dai conteggi.
   int numero=0;
   const int* eventi=nullptr;
   if(changes&&i<2&&fase<2){
    check(changes[0]>=0&&changes[0]<=128&&changes[1]>=0&&changes[1]<=128,"Ordini freni");
    numero=changes[i];
    eventi=changes+2+(i?2*changes[0]:0);
   }
   int aria=mix&&i<2?mix[i]:30;
   if(mix&&i<2){
    miscela(x.corr.fasce,aria);
    if(fase==2){
     int dato=int(max(0.f,float(x.datoPilota*.01*43)));
     x.corr.consumo=Comandi::dose(dato,aria,0);
    }
   }
   // Per pilota: 10 mescole, 10 condizioni, tre scelte, R disponibili, personale.
   int* rack=tyres && i<2 ? tyres+i*26 : nullptr;
   if(rack){
    for(int j=0;j<10;j++)
     check(rack[j]>=1&&rack[j]<=5&&rack[10+j]>=0&&rack[10+j]<=100,"Gomme");
    for(int j=20;j<23;j++)check(rack[j]>=1&&rack[j]<=10,"Numero treno");
    int selected=rack[20]-1;
    x.gomme={rack[selected],rack[10+selected],0,selected==9};
   }
   if(fase<2){
    int partenze=i<2?1:3;
    int inizio=monitor?monitor[i<2?196:198+i-2]:0;
    // Ritardo individuale in millisecondi rispetto alla prima uscita dai box.
    if(monitor&&i<2){
     int ritardo=monitor[880+i];
     check(ritardo>=0&&ritardo<limite-inizio,"Orario uscita");
     inizio+=ritardo;
    }
    int record=0,prossimo=inizio;
    for(int uscita=0;uscita<partenze && prossimo<limite;uscita++){
    if(clima){
     x.condizioni->piove=piove(prossimo);
     x.condizioni->termico=clima[5*camp(prossimo)+1];
     if(i>=2)x.gomme=piove(prossimo)?Treno{5,100,0,true}:Treno{row[5]==5?2:row[5],100,0,false};
    }
    int giri=i<2 && stint?stint[i]:(fase?4:3);

    if(!giri){tempi[id]=fase?row[18]:0;continue;}
    check(giri>=3&&giri<=(fase?12:32),"Giri sessione");
    int* console=i<2&&monitor?monitor+98*i:nullptr;
    int fine=console&&console[1]?console[1]:giri;
    check(fine>=2&&fine<=giri,"Richiamo");
    {
     check(!console||(console[0]>=-100&&console[0]<=100),"Stile");
     Comandi ordine;ordine.campo38=aria;ordine.stile=console?console[0]:0;
     x.stileProve=ordine.curva(0);
     x.corr.consumo=ordine.consumo(x.datoPilota,0);
    }
    Griglia singola;singola.posti.push_back({{id},1,1,1,true});
    map<int,Piano> pp;int autonomia=i<2&&fuel?fuel[i]:giri;
    check(autonomia>=1&&autonomia<=32,"Autonomia");
    // Arrotonda al litro superiore, includendo il tratto prima del traguardo.
    pp[id].riserva=((autonomia*c.metri*(x.corr.consumo+1)+9999)/10000)*10000;
    // Stima provvisoria: scarto in litri deterministico per uscita.
    if(rack && rack[24]>0 && rack[24]<5){
     int errore=5-rack[24];
     unsigned estrazione=(seed*1664525u+1013904223u+id*7919u)%100;
     if(estrazione<unsigned(errore*5))
      pp[id].riserva=max(10000,pp[id].riserva-errore*10000);
    }
    if(i<2&&fuel)fuel[2+i]=pp[id].riserva;
    map<int,Dinamica> v;v.emplace(id,x);
    Crono run(singola,c,giri,pp,move(v),gomme,seed);
    int orologio=prossimo,campione=clima?camp(prossimo):0;
    int motivo=0;
    double precedente=0,migliore=0;
    int passaggio=0,ordineFreni=0;bool vuoto=false;
    while(!run.stato().finita()&&run.ora()<500000){
     int ms=prossimo+run.ora()*10;
     // Il primo transito avvia il cronometro. Il tempo esposto include il traffico.
     if(ordineFreni<numero&&passaggio){
      int trascorso=orologio-inizio+max(0,int((run.ora()-precedente)*10));
      while(ordineFreni<numero&&eventi[2*ordineFreni]<=trascorso){
       run.bilancia(id,eventi[2*ordineFreni+1],forzaPilota);
       ++ordineFreni;
      }
     }
     if(clima&&camp(ms)!=campione){
      campione=camp(ms);
      run.climaSessione(clima[5*campione+1],piove(ms));
     }
     run.aggiorna();
     if(run.dati(id).emergenze){vuoto=true;break;}
     double ora=run.dati(id).ultimo;
     if(ora<=precedente)continue;
     if(passaggio>=1){
      int durata=int(round((ora-precedente)*10)),perdita=0;
      bool lanciato=passaggio>=2&&passaggio<fine;
      // Stima dell'incontro in pista interpolando i due passaggi al traguardo.
      if(console&&lanciato){
       for(auto [inizio,fineAI]:passaggi){
        int distacco=orologio-inizio;
        if(distacco>=0&&distacco<fineAI-inizio&&fineAI>=orologio+durata-1000)
         perdita=max(perdita,min(1800,250+(fineAI-orologio-durata+1000)/3));
       }
       unsigned rischio=unsigned(max(0,console[0]));
       unsigned dado=(seed^(id*2654435761u)^(passaggio*2246822519u));
       dado=(dado^(dado>>16))*3266489917u;
       if(dado%1000000u<rischio*rischio*((clima?piove(ms):bool(row[7]))?3u:1u)){motivo=2;lanciato=false;}
      }
      durata+=perdita;
      if(!console)passaggi.emplace_back(orologio,orologio+durata);
      orologio+=durata;
      if(lanciato&&(!migliore||durata<migliore))migliore=durata;
      if(monitor&&i>=2&&lanciato&&passaggio<=11){
       int indiceTempo=308+20*(i-2)+2*(uscita*(giri-2)+passaggio-2);
       monitor[indiceTempo]=orologio;
       monitor[indiceTempo+1]=record?min(record,int(migliore)):int(migliore);
      }
      if(console){
       auto campione=console+2+3*(passaggio-1);
       campione[0]=durata;
       campione[1]=max(0,run.dati(id).pista.riserva);
       campione[2]=run.dati(id).gomme.condizione;
       monitor[242+i*32+passaggio-1]=perdita;
      }
      if(!motivo&&orologio>=limite&&passaggio<fine)motivo=1;
     }
     precedente=ora;++passaggio;
     if(motivo||passaggio>fine)break;
    }
    check(motivo||vuoto||(passaggio>fine&&(fine==2||migliore>0)),"Tempo");
    if(i<2&&fuel){
     fuel[4+i]=vuoto?0:max(0,run.dati(id).pista.riserva);
     fuel[6+i]=vuoto;
     fuel[8+i]=max(0,passaggio-1);
    }
    if(monitor){
     if(i<2)monitor[306+i]=motivo;
     else {
      int pos=748+6*(i-2)+2*uscita;
      monitor[pos]=prossimo;monitor[pos+1]=orologio;
      monitor[220+i-2]=orologio;
     }
    }
    if(migliore&&(!record||migliore<record))record=int(round(migliore));
    tempi[id]=record;
    // Tre finestre separate con un intervallo ai box.
    prossimo=max(orologio+60000,inizio+(uscita+1)*limite/3);
    if(fase&&row[18]&&!tempi[id])tempi[id]=row[18];
    if(fase&&row[18])tempi[id]=min(tempi[id],row[18]);
    if(rack)rack[9+rack[20]]=run.dati(id).gomme.condizione;
    }
   }else{
    if(clima){
     x.condizioni->termico=clima[5*camp(0)+1];
     x.condizioni->piove=piove(0);
     if(i>=2){
      ruoliIA[id]=1+i%2;
      x.gomme=piove(0)?Treno{5,100,0,true}:Treno{row[5]==5?2:row[5],100,0,false};
     }
    }
    x.rischio.emplace();
    if(i<2&&monitor){
     // 877 attiva il calcolo per giro, 878..879 sono le condizioni dei motori.
     if(monitor[877]==1){
      check(monitor[878+i]>=0&&monitor[878+i]<=100,"Condizione motore");
      x.residuoMotore=monitor[878+i];
      int durata=durataMiscela(600000,aria); // base provvisoria
      x.perditaGiro=durata?float(100.L*c.metri/durata):100.f;
     }
     int stato=clamp(monitor[880+i],0,100);
     // 870..875 sono liberi nella fase gara. La base di usura resta provvisoria.
     int soglia=3+(100-stato)/3;
     if(monitor[876])soglia+=effettoAssemblaggio(monitor+870,monitor[875]);
     x.rischio->guasto=Guasto::estrai(clamp(soglia,0,100),laps,c.metri,pericoli);
    }else x.rischio->guasto=Guasto::ia(gp+1,3,laps,c.metri,pericoli);
    int stops=row[17];check(stops==1||stops==2,"Strategia");
    tempi[id]=row[18];
    auto& p=piani[id];
    // Carico per frazione, con margine per arrotondamenti e partenza.
    int stint=(laps+stops)/(stops+1);
    p.riserva=(stint+1)*c.metri*(x.corr.consumo+1);
    if(rack){
     p.riserva=((p.riserva+9999)/10000)*10000;
     p.treno=rack[20];
     x.boxGestito.emplace(SquadraBox{rack[24],rack[25]},p.riserva/10000,rack[23]);
     x.boxGestito->compagno=rows[(1-i)*stride+1]+1;
     x.boxGestito->guida=i+1;
     for(int j=1;j<=10;j++)x.boxGestito->treni[j]={rack[j-1],rack[9+j],0,j==10};
    }
    for(int j=1;j<=stops;j++){
     int g=1+j*laps/(stops+1);
     p.coda[j-1]={g,g-1,p.riserva,rack?rack[20+j]:-1};
    }
    autoD.emplace(id,x);
   }
  }
  Weekend w(elenco,{rows[1]+1,rows[stride+1]+1});
  if(fase)w.passaAlleQualifiche();
  for(auto [id,ms]:tempi)if(ms)w.registra(id,2,ms);
  auto gr=w.ordine();
  if(fase<2){
   for(auto& p:gr.posti){
    *out++=p.riga.id-1;*out++=p.tempo;*out++=p.riga.flag6e0;
   }
   return 24;
  }
  // Solo gara: 0..399 stili dei due piloti per giro del leader.
  bool muro=monitor&&monitor[850]==3751;
  int limiteGiri=muro?monitor[851]:-1;
  array<int,2> nostri{};
  if(muro){
   check(limiteGiri>=-1&&limiteGiri<=laps,"Giro muretto");
   for(auto r:gr.partenti())for(int i=0;i<2;i++)if(r.id==rows[i*stride+1]+1){
    nostri[i]=r.id;
    auto& x=autoD.at(r.id);
    x.comandi.emplace();x.comandi->squadra=rows[0]+1;
    x.comandi->campo38=mix?mix[i]:30;
    x.ramo708.emplace();x.ramo708->usa14=true;
   }
  }
  Crono corsa(gr,c,laps,piani,move(autoD),gomme,seed);
  int ultimoOrdine=-1;
  int campione=clima?camp(0):0;
  while(!corsa.stato().finita()&&corsa.ora()<4000000){
   int giro=corsa.giriLeader();
   if(giro==limiteGiri&&giro<laps)break;
   if(muro&&giro!=ultimoOrdine&&giro<laps){
    ultimoOrdine=giro;
    for(int i=0;i<2;i++)if(nostri[i]&&corsa.stato().leggi(nostri[i]).attiva())
     corsa.comando(nostri[i],0,monitor[2*giro+i]);
   }
   int ms=corsa.ora()*10;
   if(clima&&camp(ms)!=campione){
    campione=camp(ms);
    corsa.climaSessione(clima[5*campione+1],piove(ms),&ruoliIA);
   }
   corsa.aggiorna();
  }
  if(monitor)monitor[863]=corsa.ora()*10;
  check(corsa.stato().finita()||corsa.giriLeader()==limiteGiri,"GP incompleto");
  if(muro){
   monitor[852]=corsa.stato().finita();
   monitor[853]=corsa.giriLeader();
   for(int i=0;i<2;i++)if(nostri[i]){
    auto& a=corsa.stato().leggi(nostri[i]);auto& x=corsa.dati(nostri[i]);
    int* dati=monitor+400+10*i;
    dati[0]=!a.attiva()&&!a.arrivo?2:a.arrivo||corsa.stato().finita()?3:1;
    dati[1]=max(0,a.giro-1);
    dati[2]=int(round(x.ultimoGiro*10));dati[3]=int(round(x.migliore*10));
    dati[4]=a.piano.coda.front().giro;
    dati[5]=max(0,x.pista.riserva);dati[6]=a.box||!a.attiva()?0:int(round(x.pista.v));
    dati[7]=x.gomme.condizione;dati[8]=int(round(x.residuoMotore));dati[9]=a.box;
   }
  }
  auto ordine=corsa.stato().classifica();
  for(auto r:ordine){
   auto& a=corsa.stato().leggi(r.id);auto& x=corsa.dati(r.id);
   if(monitor&&x.perditaGiro>0){
    int pilota=r.id==rows[1]+1?0:1;
    monitor[878+pilota]=int(round(x.residuoMotore));
   }
   if(monitor&&x.rischio)monitor[882+r.id-1]=x.rischio->ritiro;
   if(x.boxGestito&&tyres){
    int pilota=r.id==rows[1]+1?0:1;
    int* rack=tyres+26*pilota;
    if(monitor){
     // In gara gli intervalli delle prove sono liberi. Esporta millisecondi.
     auto tempiBox=monitor+864+3*pilota;
     tempiBox[0]=10*x.boxGestito->attesaTotale;
     tempiBox[1]=10*x.boxGestito->ultimo;
     tempiBox[2]=10*x.boxGestito->migliore;
    }
    for(int j=1;j<=10;j++)rack[9+j]=x.boxGestito->treni[j].condizione;
    rack[9+a.piano.treno]=x.gomme.condizione;
    rack[23]=x.boxGestito->bagnato;
   }
   *out++=r.id-1;*out++=int(round(x.arrivo*10));*out++=a.giro-1;
   *out++=a.piano.numero;*out++=x.tempoBox*10;*out++=int(round(x.migliore*10));
   *out++=x.emergenze;
  }
  return int(ordine.size());
 }catch(...){return -1;}
}

extern "C" int pubblicita334(const int* tab,const int* selected,int level,int target,int mood,int years,int* out) noexcept {
 try {
  if(!tab||!selected||!out||level<1||level>9)return 0;
  officina::TariffeSponsor t;
  std::copy_n(tab,56,t.tipi.begin());
  std::copy_n(tab+56,25,t.prezzi.begin());
  std::copy_n(tab+81,5,t.pesi.begin());
  officina::RegistroSponsor r{};
  for(int i=0;i<56;i++)if(selected[i])r.spazi[i]={1,2};
  auto v=t.valuta(r,level);
  out[0]=v.peso;out[1]=v.importo;
  if(mood==5)return 5;
  return target?officina::Offerta::valuta(v.importo,target,mood,years).grado:1;
 }catch(...){return 0;}
}
extern "C" float reputazione334(float value,int p,int q,int retires,unsigned seed) noexcept {
 officina::Sequenza rng{seed};
 officina::EvoluzioneIA e{};
 e.reale=value;
 int x=officina::voto(p,rng,retires&1);
 int y=officina::voto(q,rng,retires&2);
 e.dopoGP(x,y);
 return e.reale;
}

// Ottobre: conserva i due sedili del giocatore e le trattative aperte.
extern "C" int mercato336(unsigned seed,int team,const int* roster,const int* levels,
                            const int* skills,const int* reserved,int* out) noexcept {
 using namespace officina;
 if(!roster||!levels||!skills||!reserved||!out||team<0||team>=19)return 0;
 try {
  Stagione st;
  Sequenza rng{seed};
  for(int i=0;i<59;i++){
   auto& p=st.piloti[i+1];
   p.a8=skills[4*i];p.b0=skills[4*i+1];
   p.bc=skills[4*i+2];p.b8=skills[4*i+3];
   if(reserved[i])p.mesi=12;
  }
  for(int t=0;t<19;t++){
   auto& s=st.mondiale.squadre[t+1];
   s.gestita=t==team;s.livello=levels[t];
   for(int j=0;j<2;j++){
    int i=roster[t*2+j];
    if(i<0||i>=59||st.piloti[i+1].team)return 0;
    auto& p=st.piloti[i+1];
    p.team=t+1;p.ruolo=j+1;
    if(t==team)p.mesi=12;
   }
  }
  // Il sedile del pilota in trattativa deve restare contendibile.
  for(int i=0;i<59;i++)if(reserved[i])st.piloti[i+1].team=0;
  st.mercato(false,rng);
  std::fill_n(out,38,-1);
  for(auto& [id,p]:st.piloti)if(p.prossimo){
   int pos=(p.prossimo-1)*2+p.posto-1;
   if(pos<0||pos>=38||out[pos]!=-1)return 0;
   out[pos]=id-1;
  }
  for(int j=0;j<38;j++)if(j/2!=team&&out[j]<0)return 0;
  return 1;
 }catch(...){return 0;}
}

extern "C" int pilota337(unsigned seed,int age,int focus,int mode,int* out) noexcept {
 using namespace officina;
 if(!out)return -1;
 Sequenza rng{seed};
 Contratto p{};p.eta=age;p.bc=focus;
 if(mode==0){p.settembre(false,rng);return p.ritiro;}
 if(mode==1){p.invecchia(false,rng);return p.bc;}
 TabelleIA names{};
 Corridore c{};Debuttante d{};
 auto pick=rng;
 int first=pick.estrai(0,70);
 d.genera(names,p,c,rng);
 int fields[]={first,d.ritratto-56,p.eta,p.compleanno,d.peso,int(p.stipendio),p.b0,d.a4,p.a8,p.bc,c.campoC0,p.b8,d.c4,d.statura,d.campo6c,d.ac};
 std::copy_n(fields,16,out);
 return 1;
}

extern "C" int prestazione338(unsigned seed,int points,int retired,int level,int managed,int* stats) noexcept {
 if(!stats||points<0||points>10||level<1||level>9)return 0;
 officina::Sequenza rng{seed};
 officina::Corridore p{};
 p.campoB0=stats[0];p.campoC0=stats[1];
 officina::prestazione(p,points,retired,level,rng);
 stats[0]=p.campoB0;stats[1]=p.campoC0;
 if(managed)stats[2]=std::max(1,stats[2]-rng.estrai(1,2));
 return 1;
}

extern "C" int tecnico339(unsigned seed,int employed,int years,int level) noexcept {
 if(years<0||years>8003||level<0||level>5)return -1;
 officina::Contratto p{};
 p.team=employed;p.livello=level;
 officina::Sequenza rng{seed};
 for(int i=0;i<years;i++)p.invecchia(true,rng);
 return p.livello;
}
extern "C" int ritardo339(int level,int count) noexcept {
 try{return officina::SquadraBox{level,count}.ritardo();}
 catch(...){return -1;}
}

extern "C" int tecnici340(unsigned seed,int managed,const int* data,int* out) noexcept {
 using namespace officina;
 if(!data||!out||managed<1||managed>19)return 0;
 try{
  Stagione s;
  Sequenza rng{seed};
  for(int t=1;t<=12;t++)s.mondiale.squadre[t].gestita=t==managed;
  s.mondiale.squadre[managed].gestita=true;
  for(int i=0;i<76;++i,data+=7){
   auto& p=s.tecnici[i+1];
   p.team=data[0];p.ruolo=data[1];p.mesi=data[2];p.eta=data[3];
   p.prossimo=data[4];p.posto=data[5];p.ritiro=data[6];
   if(!p.prossimo)p.settembre(true,rng);
   out[4*i]=p.ritiro;
  }
  s.mercato(true,rng);
  for(auto& [id,p]:s.tecnici){
   int j=4*(id-1);
   out[j+1]=p.prossimo;out[j+2]=p.posto;
   out[j+3]=p.prossimo&&p.prossimo!=managed?rng.estrai(80,120):100;
  }
  return 1;
 }catch(...){return 0;}
}

extern "C" int reparti342(unsigned seed,const int* risultati,const int* livelli,
                          const int* capi,int* dati) noexcept {
 using namespace officina;
 if(!dati)return 0;
 Sequenza rng{seed};
 int livello=0,insuccessi=0;
 if(risultati){
  if(!livelli||!capi)return 0;
  int totale=0;
  for(int i=0;i<2;i++){
   int pos=risultati[2*i];
   bool ritiro=risultati[2*i+1]!=0;
   totale+=voto(pos,rng,ritiro);
   if(!pos||ritiro)insuccessi++;
  }
  livello=livelli[totale/2];
 }
 for(int d=0;d<5;d++,dati+=3){
  ClimaReparto r{dati[0],dati[1],dati[2]};
  if(!r.valido())return 0;
  if(risultati)r.dopoGara(livello,capi[d*2],capi[d*2+1],insuccessi,rng);
  dati[0]=r.motivazione;dati[1]=r.soddisfazione;dati[2]=r.pressione;
 }
 return 1;
}

// Una riga per posizione di montaggio: progetto presente, totale, utilizzati.
extern "C" int collaudo345(int driver,int intelligence,int* rows) noexcept {
 using namespace officina;
 if(!rows||driver<0||driver>=59||intelligence<0||intelligence>100)return -1;
 try {
  constexpr int types[]={2,3,14,16,15,11,13,12,6};
  RegistroProve reg;
  RegistroProve::Turno turno{driver+1,intelligence,{}};
  for(int j=0;j<9;++j){
   auto p=rows+3*j;
   if(!p[0])continue;
   if(p[2]<0||p[2]>p[1]||p[1]>160)return -1;
   turno.montati[types[j]]=j+1;
   reg.totali[{types[j],j+1}]=p[1];
  }
  Collaudo::sessione(reg,turno,false);
  for(auto& e:reg.storico)rows[3*(e.progetto-1)+1]+=e.punti;
  return int(reg.storico.size());
 }catch(...){return -1;}
}

// Un livello di progetto equivale provvisoriamente a dieci passi sul primo asse.
extern "C" int costo346(int level) noexcept {
 if(level<1||level>5)return 0;
 return officina::Versioni::costo({0,0,0,0},{10,0,0,0},level);
}
// Traduzione provvisoria nella scala 1–5 dei preventivi di produzione.
extern "C" int sviluppo346(int points,int used,int grade,int level,int* out) noexcept {
 using namespace officina;
 if(!out||grade<1||grade>=5||used<0||used>points||points>160||
    !Collaudo::candidato(points,used,true,true,true))return 0;
 int cost=costo346(level);
 if(!cost||(points-used<cost&&points<160))return 0;
 out[0]=std::min(points,used+cost);
 out[1]=grade+1;
 return 1;
}

extern "C" int galleria351(const char* data,int n,const int* bonus,int front,int rear,double* out) noexcept {
 using namespace officina;
 if(!data||n!=94944||!bonus||!out||front<0||front>90||rear<0||rear>90)return 0;
 try {
  Bytes b(2128586,0);
  for(int p:{0xf594,0x4728,0x4774,0x4760,0x4754}){
   b.replace(0x1ee600+p,8,data,8);data+=8;
  }
  auto r=lettura351(Galleria(b),calcola(componenti346(bonus).first),front,rear,bonus+9);
  out[0]=r.carico;out[1]=r.resistenza;out[2]=r.graficoStabilita/1000.;
  out[3]=r.insieme[0];out[4]=r.insieme[1];
  return 1;
 }catch(...){return 0;}
}

// Due vetture possono condividere il progetto, anche con matricole diverse.
extern "C" int ricerca346(const char* data,int n,int level,const int* ids,int* points) noexcept {
 using namespace officina;
 if(!data||(n!=576&&n!=672&&n!=708&&n!=960&&n!=1092)||!ids||!points)return -1;
 try {
  Bytes exe(2128586,0);
  exe.replace(620032+0x13435,24,data+552,24);
  RegistroProve reg;
  RegistroProve::Turno cars[2]{};
  constexpr int types[]={2,3,14,16,15,11,13,12,6};
  int slots[18]{};
  for(int j=0;j<18;++j){
   int id=ids[j],type=types[j%9];
   if(!id)continue;
   if(id<1||id>18||(slots[id-1]&&slots[id-1]!=type))return -1;
   slots[id-1]=type;
   int value=points[id-1];
   if(value<0||value>160)return -1;
   reg.totali[{type,id}]=value;
   cars[j/9].montati[type]=id;
  }
  Collaudo::coppia(reg,cars[0],cars[1],exe,level);
  int gain=0;
  for(auto& e:reg.storico){
   points[e.progetto-1]+=e.punti;
   gain+=e.punti;
  }
  return gain;
 }catch(...){return -1;}
}

// Ricostruzione dalla sede sul CD e dalle conferme datate. Nessun addebito al caricamento.
extern "C" int stabilimento347(const char* data,int n,int team,const char* tables,int size,unsigned seed,const int* jobs,int count,
                               int* plots,int* active,int* quotes) noexcept {
 using namespace officina;
 if(!data||n!=94944||!tables||(size!=672&&size!=708&&size!=960&&size!=1092)||team<0||team>=19||count<0||count>24||(!jobs&&count)||
    !plots||!active||!quotes)return 0;
 try {
  Stabilimento site(Bytes(data+n-19*1212,19*1212),team+1,0);
  // 4BA98: i record della squadra e i lotti fisici hanno indici distinti.
  auto initial=site.lotti;
  site.lotti={};
  Sequenza rng{seed};
  for(auto l:initial)if(l.tipo){
   int plot;
   do{plot=rng.estrai(0,23);}while(site.lotti[plot].tipo);
   site.lotti[plot]=l;
  }
  Scuderia ledger{};
  const Bytes terrain(tables+576,96);
  auto extra=[&](int slot){
   check(slot>=1&&slot<=24,"Lotto");
   return int(le(terrain,4*(slot-1)));
  };
  // E7437 controlla le sedi già operative. E638D calcola le ore alla consegna.
  constexpr int limits[]={4,4,4,4,5};
  for(int slot=1;slot<=24;++slot)for(int type=1;type<=5;++type){
   Cantieri preview;
   preview.conferma(ledger,slot,type,extra(slot));
   *quotes++=int(preview.spese[type-1]);
   *quotes++=(preview.lotti[slot-1].ore+23)/24;
  }
  int last=0;
  for(int i=0;i<count;++i){
   int age=jobs[3*i],slot=jobs[3*i+1],type=jobs[3*i+2];
   if(age<0||(i&&age>last))return 0;
   // Dopo 320 giorni sono conclusi anche i lavori più lunghi.
   if(i)site.avanza(24*std::min(last-age,320));
   if(type<1||type>5||site.attivi(type)>=limits[type-1])return 0;
   site.conferma(ledger,slot,type,extra(slot));
   last=age;
  }
  site.avanza(24*std::min(last,320));
  for(auto l:site.lotti){*plots++=l.tipo;*plots++=(l.ore+23)/24;}
  for(int i=1;i<=5;++i)*active++=site.attivi(i);
  for(int limit:limits)*active++=limit;
  return 1;
 }catch(...){return 0;}
}

// C7C88–C7ECE. Fascia di organico per le sedi operative più quella proposta.
extern "C" int organico347(int type,int sites,int* out) noexcept {
 if(!out||type<1||type>4||sites<1||sites>24)return 0;
 out[0]=std::array<int,4>{2,3,3,5}[type-1]*sites;
 out[1]=std::array<int,4>{6,8,6,12}[type-1]*sites;
 return 1;
}

// F1.EXE 936CF e 3392D. I lotti occupati comprendono i lavori in corso.
// I cinque contatori FDF68..FDF78 raccolgono gli investimenti stagionali.
extern "C" int gestione348(const int* counts,int investments) noexcept {
 if(!counts||investments<0||investments>24*11000000)return -1;
 int annual=300000+investments,total=0;
 constexpr int rate[]={50000,100000,100000,50000,50000+5000+50000};
 for(int i=0;i<5;++i){
  if(counts[i]<0||counts[i]>24)return -1;
  total+=counts[i];
  annual+=rate[i]*counts[i];
 }
 return total>24?-1:annual/12;
}

// C7C2F: produttività in funzione di sedi attive e meccanici nelle cinque fasce.
extern "C" int reparto350(const char* tables,int size,int slot,int level,int sites,const int* crew,int x,int y,int single,int* cost) noexcept {
 using namespace officina;
 if(!crew||sites<0||sites>24||slot<0||slot>9||level<1||level>5)return -1;
 int n=0,skill=0;
 for(int k=0;k<5;++k){
  if(crew[k]<0||crew[k]>100000)return -1;
  n+=crew[k];skill+=crew[k]*(k+1);
 }
 float ratio=float(n)/std::max(1,sites);
 if(slot==9){
  // 63F90, modalità manuale: correzione della resistenza per progetto.
  float penalty=ratio<3?3-ratio:ratio>6?(ratio-6)/6:1;
  return std::max(0,3-int(std::round(penalty)));
 }
 if(!tables||size!=1092||!cost||x<0||x>(single?160:64)||y<0||y>64)return -1;
 try {
  float factor=ratio<2?3-ratio:ratio>6?1+(ratio-6)*.3:1-(ratio-2)*.125;
  factor*=1-((n?float(skill)/n:0)-1)*.1;
  Bytes b(2128586,0);
  b.replace(0x1ee600+0xd348,72,tables+672,72);
  b.replace(0x1ee600+0xcc84,216,tables+744,216);
  // 59D0D e 59D9F: differenze dei cursori CE94 e CE98 dalla base.
  auto quote=Disegno::preventivo(b,slot,level,factor,x,y,single!=0);
  *cost=quote.costo;
  return std::max(1,quote.giorni);
 }catch(...){return -1;}
}

// 63EB6. Il serbatoio non riceve la riduzione. Il parametro aerodinamico
// non può scendere sotto la metà del primo asse del progetto.
extern "C" int resistenza348(int score,int previous,int gain) noexcept {
 if(score<0||score>15||previous<0||previous>20||gain<0||gain>3)return -1;
 int next=previous+gain;
 return 50-score-next>=(60+score)/2?next:previous;
}

extern "C" int wind_limit350(int code,int previous,int gain) noexcept {
 using namespace officina;
 try {
  if(previous<0||previous>20||gain<0||gain>3||previous+gain>20)return previous;
  if(code<=-offset350){
   auto p=decode350(code,2).progetto;
   return p.p58-gain>=p.p50/2?previous+gain:previous;
  }
  int q=code%32,x=(code/1024)%65;
  return 50-q-previous-gain>=std::min(100,60+q+x*100/160)/2?previous+gain:previous;
 }catch(...){return previous;}
}

// 334E6: in gennaio applica i contratti IA già selezionati a ottobre.
// Gli ingaggi della squadra gestita seguono invece le offerte del giocatore.
extern "C" int ingaggi353(unsigned seed,int team,const int* grid,const int64_t* annual,int64_t* out) noexcept {
 using namespace officina;
 if(!grid||!annual||!out||team<0||team>=19)return 0;
 try {
  Stagione st;
  Sequenza rng{seed};
  for(int t=0;t<19;t++){
   st.mondiale.squadre[t+1].gestita=t==team;
   for(int j=0;j<2;j++){
    int i=grid[t*2+j];
    if(i<0||i>=59||st.piloti.count(i+1)||annual[i]<0||annual[i]>=1000000000000LL)return 0;
    auto& p=st.piloti[i+1];
    st.mondiale.piloti.try_emplace(i+1);
    p.stipendio=annual[i];
    if(t!=team)p.firma(t+1,j+1);
   }
  }
  st.aggiorna(false,rng);
  for(int k=0;k<38;k++){
   auto& p=st.piloti.at(grid[k]+1);
   if(p.stipendio>=1000000000000LL)return 0;
   out[k]=p.stipendio;
  }
  return 1;
 }catch(...){return 0;}
}
