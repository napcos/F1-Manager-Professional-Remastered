#pragma once
#include "corsia.hpp"
#include "ordini.hpp"
#include "zone.hpp"
#include "meteo.hpp"
#include "rendimento.hpp"
#include "gara.hpp"
#include "eventi.hpp"
namespace officina {
struct Dinamica {
 Motore motore;
 private:
 Profilo origine{};
 int attributoA,attributoB;
 public:
 Lettura assetto(const Galleria& g,const DatiAuto& autoMontata,int angoloA,int angoloB){
  if(pista.fine||pista.pos||ultimo)throw logic_error("Assetto consentito prima del via");
  for(int tipo:{2,3,11,12,13,14,15,16})
   if(!autoMontata.parti[tipo])throw invalid_argument("Configurazione aerodinamica incompleta");
  auto r=calcola(autoMontata);
  auto lettura=g.prova(r,angoloA,angoloB);
  impostaLettura(lettura,r.indice30,angoloA,angoloB);
  return lettura;
 }
 void impostaLettura(const Lettura& lettura,int stabilita,int angoloA,int angoloB){
  if(pista.fine||pista.pos||ultimo)throw logic_error("Assetto consentito prima del via");
  auto nuovo=applica(origine,lettura);
  pilota(nuovo,attributoA,attributoB);
  check(nuovo.serie184.back()>0&&is_sorted(nuovo.serie184.begin(),nuovo.serie184.end()),"Curva non valida");
  profilo=nuovo;
  indice30=stabilita;mediaAli=(angoloA+angoloB)/2;montata=true;
  motore.v=profilo.serie184;
 }
 Lettura daMontaggio(const Galleria& g,const Scorte& sc,Luogo autoScelta,
       const map<int,int>& masse,const map<int,Progetto>& progetti,DatiAuto parametri,int a,int b){
  return assetto(g,daScorte(sc,autoScelta,masse,progetti,parametri),a,b);
 }
 // Il riferimento è la forza del pilota prima di qualsiasi correzione.
 void bilancia(int posizione,float riferimento){
  check(posizione>=0&&posizione<=94,"Freni");
  campo14=posizione;
  float scarto=float(30.-posizione*(30./47.));
  profilo.campo54=float(riferimento*(1.L-scarto*.01f));
 }
 Profilo profilo{};
 StatoPista pista{};
 Correzioni corr{};
 optional<RischioIA> rischio;
 optional<Condizioni> condizioni;
 int slick=2;
 optional<Comandi> comandi;int datoPilota=0;
 optional<RischioVettura> ramo708;
 int indice30=0,mediaAli=0,campo14=47;bool montata=false;
 Treno gomme{2,100};
 optional<BoxGestito> boxGestito;
 optional<Corsia> corsia;
 // La condizione resta frazionaria fra due passaggi sul traguardo.
 float residuoMotore=100,perditaGiro=0;
 int stileProve=0;
 int massa,scala=1000,tempoBox=0,emergenze=0;
 double arrivo=0,ultimo=0,migliore=0,ultimoGiro=0;
 Dinamica(const Circuito& c,Motore m,int a,int b,int dato196,int grammi,
          array<int,5> cambio={15,28,40,52,60},int stile=0):motore(m),attributoA(a),attributoB(b),massa(grammi){
  datoPilota=dato196;
  profilo.serie500=c.obiettivo;profilo.serie184=m.v;origine=profilo;
  pilota(profilo,a,b);corr.fasce=rapporti(cambio);
  int x=int(max(0.f,float(dato196*.01*43)+3*clamp(stile,-5,5)));
  corr.consumo=(55+x/4)/10;
 }
};
class Crono {
 Circuito circuito;
 Pneumatici pneumatici;
 Sequenza rng;
 int tempo=0,completati=0;
 int giri;
 Gara gara;
 map<int,Dinamica> autoD;
 vector<int> ids;
 struct Evento {double istante;int id;float metri;};
 optional<Zone> zone;
 map<int,int> contatti;
 set<int> restituiti;
 map<int,Linea> linee;
 Sequenza traiettorie{1};
 void traffico(){
  struct Punto{int id;float pos,v;int fase,rivale;};
  vector<Punto> gruppo;
  for(int id:ids){
   auto& a=gara.leggi(id);auto& x=autoD.at(id);
   if(!a.attiva()||a.box||(x.corsia&&x.corsia->dentro())){linee.at(id).d={};continue;}
   gruppo.push_back({id,float(fmod(a.distanza,circuito.metri)),x.pista.v,linee.at(id).d.fase,linee.at(id).d.rivale});
  }
  sort(gruppo.begin(),gruppo.end(),[](auto a,auto b){return tie(a.pos,a.id)<tie(b.pos,b.id);});
  int n=gruppo.size();
  for(int i=0;i<n;i++){
   auto u=gruppo[i],v=gruppo[(i+1)%n],w=gruppo[(i+n-1)%n];
   auto& linea=linee.at(u.id);
   if(n==1){linea.d={};continue;}
   Traffico t;t.id=u.id;t.davanti=v.id;t.dietro=w.id;t.velocita=u.v;t.velDavanti=v.v;
   t.statoDavanti=v.fase;t.statoDietro=w.fase;t.modoDavanti=ordine(v.id);
   t.gap=v.pos-u.pos+(i==n-1?circuito.metri:0);
   t.gapDietro=u.pos-w.pos+(i==0?circuito.metri:0);
   t.bersaglioDavanti=v.rivale;
   linea.avanza(*zone,t,u.pos,traiettorie);
   autoD.at(u.id).pista.v=max(0.f,t.velocita);
  }
 }
public:
 Crono(const Griglia& gr,const Circuito& c,int n,const map<int,Piano>& p,
       map<int,Dinamica> dati,const Pneumatici& gomme,unsigned seed):
  circuito(c),pneumatici(gomme),rng{seed},giri(n),gara(gr,c.metri,n,p),autoD(move(dati)){
  for(auto r:gr.partenti()){
   ids.push_back(r.id);auto& x=autoD.at(r.id);
   if(x.corsia)check(x.boxGestito&&x.corsia->metri==c.metri,"Box mancanti");
   if(x.comandi)check(x.ramo708&&x.ramo708->sessione6&&x.comandi->squadra>0,"Configurazione ordini");
   if(x.comandi)x.ramo708->campo710Indicizzato=x.comandi->stile;
   if(x.ramo708){check(x.montata,"Assetto richiesto");if(!x.rischio)x.rischio.emplace();}
   if(!x.gomme.pioggia)x.slick=x.gomme.tipo;
   x.pista.pos=float(gara.leggi(r.id).distanza);
   x.pista.indice=c.numero-1;x.pista.fine=c.metri;
   x.pista.riserva=p.at(r.id).riserva;
   if(x.condizioni)x.scala=x.condizioni->coeff(pneumatici,x.gomme,c.metri,1,giri);
  }
  gara.via();
 }
 int giriLeader()const{return completati;}
 const Gara& stato()const{return gara;}
 void bilancia(int id,int posizione,float riferimento){
  autoD.at(id).bilancia(posizione,riferimento);
 }
 const Dinamica& dati(int id)const{return autoD.at(id);}
 int ora()const{return tempo;}
 bool inCorsia(int id)const{auto& l=autoD.at(id).corsia;return l&&l->dentro();}
 Manuale& comandiBox(int id){auto& x=autoD.at(id);check(x.corsia&&x.corsia->manuale&&x.corsia->fase==Corsia::servizio,"Fuori servizio");return *x.corsia->manuale;}
 int coinvolto(int id)const{return contatti.count(id)?contatti.at(id):0;}
 void rientra(int id1,int id2,Rientro& r,CopiaGara& a,CopiaGara& b,const Eventi& e,Sequenza& s){
  check(gara.finita()&&id1!=id2&&!restituiti.count(id1)&&!restituiti.count(id2),"Rientro non valido");
  check(a.autoScelta!=b.autoScelta,"Doppia assegnazione");
  for(auto c:{&a,&b})for(int k=1;k<=16;k++)check(r.s.montato(c->autoScelta,k)==c->id[k],"Montaggio cambiato");
  auto p=gara.leggi(id1).evento,q=gara.leggi(id2).evento;
  r.fine(p,q,a,b,e,s);restituiti.insert(id1);restituiti.insert(id2);
 }
 void attivaZone(const Zone& z,unsigned seed){
  check(!tempo&&z.metri==circuito.metri,"Zone incompatibili");zone=z;traiettorie={seed};for(int id:ids)linee[id]={};
 }
 const Linea& linea(int id)const{return linee.at(id);}
 void comando(int id,int codice,int stile){
  auto& x=autoD.at(id);
  check(x.comandi&&gara.leggi(id).attiva()&&!gara.finita()&&codice>=0&&codice<=4&&stile>=-100&&stile<=100,"Ordine gara");
  x.comandi->stile=stile;
  x.ramo708->codice5d4=codice;
  x.ramo708->campo710Indicizzato=stile;
 }
 int ordine(int id)const{
  auto& x=autoD.at(id);return x.comandi?x.ramo708->codice5d4:0;
 }
 int duello(Duello& d,Traffico& t,float pos,float fine,Sequenza& s)const{
  t.modoDavanti=ordine(t.davanti);
  return d.passo(t,pos,fine,circuito.metri,s);
 }
 bool compagnoDietro(int id)const{
  auto& x=autoD.at(id);
  double minimo=circuito.metri;bool stesso=false;
  for(int j:ids){
   auto& b=gara.leggi(j);if(id==j||!b.attiva()||b.box||inCorsia(j))continue;
   double delta=fmod(gara.leggi(id).distanza-b.distanza,circuito.metri);
   if(delta<0)delta+=circuito.metri;
   if(delta<minimo){
    minimo=delta;auto& y=autoD.at(j);
    stesso=x.comandi&&y.comandi&&x.comandi->squadra==y.comandi->squadra;
   }
  }
  return stesso;
 }
 void climaSessione(int termico,bool piove,const map<int,int>* ruoliIA=nullptr){
  check(termico>=0&&termico<=100,"Temperatura");
  for(int id:ids){
   const auto& a=gara.leggi(id);if(!a.attiva())continue;
   auto& x=autoD.at(id);
   auto& k=x.condizioni.value();
   bool prima=k.piove;
   k.termico=termico;k.piove=piove;
   x.scala=k.coeff(pneumatici,x.gomme,circuito.metri,max(1,a.giro),giri);
   if(prima!=piove&&ruoliIA&&ruoliIA->count(id)&&!inCorsia(id)){
    int ruolo=ruoliIA->at(id);
    if(a.giro+ruolo<giri)gara.richiamo(id,ruolo,prima?3:2,piove?3:2);
   }
  }
 }
 int aggiornaMeteo(Meteo& m,int indice,const map<int,int>& ruoli){
  check(!gara.finita(),"Gara conclusa");
  for(int id:ids)if(gara.leggi(id).attiva()){
   check(autoD.at(id).condizioni.has_value()&&(ruoli.at(id)==1||ruoli.at(id)==2),"Dati meteo");
  }
  check(indice>=0&&indice<=111&&m.aria[indice]>=0&&m.aria[indice]<=100,"Campione termico");
  int prima=m.stato,dopo=m.aggiorna(indice,rng),soste=0;
  for(int id:ids){
   auto& a=gara.leggi(id);if(!a.attiva())continue;
   auto& x=autoD.at(id);
   x.condizioni->termico=m.aria[indice];
   x.condizioni->piove=dopo==3;
   x.scala=x.condizioni->coeff(pneumatici,x.gomme,circuito.metri,max(1,a.giro),giri);
   if(!inCorsia(id)&&a.giro+ruoli.at(id)<giri)soste+=gara.richiamo(id,ruoli.at(id),prima,dopo);
  }
  return soste;
 }
 private:
 void verificaEvento(int id){
  auto& x=autoD.at(id);auto& a=gara.leggi(id);
  if((x.corsia&&x.corsia->dentro())||!x.rischio||!a.attiva()||gara.finita()||!a.giro)return;
  auto& r=*x.rischio;
  if(r.guasto.giro==a.giro&&x.pista.pos>r.guasto.punto){
   r.ritiro=2000;gara.ritira(id,2000);return;
  }
  if(r.errore.punto<0||x.pista.pos<=r.errore.punto)return;
  int vicino=0;double gap=20;
  for(int j:ids){
   auto& b=gara.leggi(j);double d=a.distanza-b.distanza;
   if(zone){d=fmod(d,circuito.metri);if(d<0)d+=circuito.metri;}
   if(j!=id&&b.attiva()&&!b.box&&!inCorsia(j)&&d>=0&&d<gap){vicino=j;gap=d;}
  }
  Partecipante primo{},secondo{};primo.posizione=x.pista.pos;
  if(vicino){secondo.posizione=primo.posizione-gap;secondo.velocita=autoD.at(vicino).pista.v;}
  if(!r.errore.applica(primo,vicino?&secondo:nullptr,1,false,false,rng))return;
  if(!primo.fermo){++r.lievi;r.penalita=true;return;}
  r.ritiro=3000;gara.incidente(id,secondo.fermo?vicino:0);
  if(secondo.fermo){
   auto& y=autoD.at(vicino);if(y.rischio)y.rischio->ritiro=3000;
   contatti[id]=vicino;contatti[vicino]=id;
  }
 }
 public:
 void aggiorna(int dt=5){
  check(dt>0&&dt<=10&&!gara.finita(),"Passo gara");
  for(int id:ids){auto& x=autoD.at(id);auto& a=gara.leggi(id);
   if(x.corsia&&a.attiva())x.corsia->aggiorna(a.giro,a.piano.coda.front(),a.distanza);
  }
  if(zone)traffico();
  array<Evento,24> eventi{};int quanti=0;
  for(int id:ids){
   auto& x=autoD.at(id);if(!x.comandi||!gara.leggi(id).attiva())continue;
   if(inCorsia(id)){x.corr.ordine=1;continue;}
   x.corr.ordine=Comandi::fattore(ordine(id),ordine(id)==3&&compagnoDietro(id));
  }
  for(int id:ids){
   auto& a=gara.leggi(id);if(!a.attiva())continue;
   auto& x=autoD.at(id);int attesa=min(dt,a.box);
   if(x.corsia){
    auto& l=*x.corsia;
    if(l.fase==Corsia::entrata&&a.distanza>=l.inizio+l.piazzola-0.0001){
     l.fase=Corsia::servizio;gara.fermaManuale(id);x.pista.v=0;
     l.manuale.emplace(x.pista.riserva,x.boxGestito->capacita);
    }
    if(l.fase==Corsia::servizio){
     auto& m=*l.manuale;auto& box=*x.boxGestito;
     if(m.fase!=Manuale::partita){
      for(int k=0;k<dt;k++)m.impulso();
      x.tempoBox+=dt;l.tempo+=dt;continue;
     }
     int n=a.piano.treno;
     if(m.operazione==4){
      int scelta=a.piano.coda.front().treno;
      if(scelta<=0)scelta=x.condizioni&&x.condizioni->piove?10:1;
      check(scelta>0&&scelta<=10&&n>=1&&n<=10,"Treno manuale");
      box.treni[n]=x.gomme;n=scelta;
      if(n==10&&box.bagnato>1){--box.bagnato;box.treni[10]={5,100,0,true};}
      x.gomme=box.treni[n];if(n!=10)x.slick=x.gomme.tipo;
      x.scala=x.condizioni?x.condizioni->coeff(pneumatici,x.gomme,circuito.metri,a.giro,giri):1000;
     }
     box.erogato=m.riserva-x.pista.riserva;box.ultimo=l.tempo;
     if(!box.migliore||l.tempo<box.migliore)box.migliore=l.tempo;
     gara.fineManuale(id,m.riserva,n);x.pista.riserva=m.riserva;
     l.fase=Corsia::uscita;l.tempo=0;++l.soste;l.manuale.reset();attesa=0;
    }
   }
   if(attesa){gara.servizio(id,attesa);x.tempoBox+=attesa;}
   int attivo=dt-attesa;if(!attivo)continue;
   auto& s=x.pista;x.corr.accelerazione=fattoreMassa(x.massa,s.riserva);
   if(x.rischio&&x.rischio->penalita)x.corr.accelerazione=x.corr.accelerazione*80/100;
   int scala=max(1,x.scala+x.stileProve);
   if(x.comandi){
    int scarto=x.ramo708->riferimento730-x.mediaAli;
    scala=max(1,scala+x.comandi->curva(scarto));
    x.corr.consumo=x.comandi->consumo(x.datoPilota,scarto);
   }
   float vecchiaPos=s.pos;int vecchiaRiserva=s.riserva;
   passo(s,x.motore,circuito,x.profilo,attivo,scala,x.corr);
   float metri=float(attivo*double(s.v)/360.);
   if(x.corsia&&x.corsia->dentro()){
    auto& l=*x.corsia;
    if(l.limitata(a.distanza))s.v=min(s.v,float(l.limite));
    metri=float(attivo*double(s.v)/360.);
    if(l.fase==Corsia::entrata)metri=min(metri,float(max(0.,l.inizio+l.piazzola-a.distanza)));
    s.pos=vecchiaPos+metri;s.riserva=int(float(vecchiaRiserva)-metri*x.corr.consumo);
   }
   if(s.riserva<=0)++x.emergenze;
   gara.aggiornaRiserva(id,s.riserva);s.riserva=a.piano.riserva;
   double manca=(a.giro+1)*circuito.metri-a.distanza;
   if(metri>=manca)eventi[quanti++]={tempo+attesa+attivo*manca/metri,id,metri};
   else gara.avanza(id,metri);
  }
  for(int id:ids)verificaEvento(id);
  sort(eventi.begin(),eventi.begin()+quanti,[&](auto a,auto b){
   if(a.istante!=b.istante)return a.istante<b.istante;
   // A parità di ingresso in piazzola la prima guida ha la precedenza.
   auto priorita=[&](int id){
    const auto& x=autoD.at(id);
    const auto& v=gara.leggi(id);
    return x.boxGestito&&v.piano.coda.front().giro==v.giro+1?x.boxGestito->guida:0;
   };
   return make_pair(priorita(a.id),a.id)<make_pair(priorita(b.id),b.id);
  });
  for(int i=0;i<quanti&&!gara.finita();i++){
   auto e=eventi[i];auto& x=autoD.at(e.id);auto& a=gara.leggi(e.id);
   if(!a.attiva())continue;
   gara.avanza(e.id,e.metri);
   if(a.giro>1){
    x.residuoMotore=max(0.f,x.residuoMotore-x.perditaGiro);
    completati=max(completati,a.giro-1);
    double giro=e.istante-x.ultimo;
    x.ultimoGiro=giro;
    if(!x.migliore||giro<x.migliore)x.migliore=giro;
    if(x.condizioni){
     auto& k=*x.condizioni;
     pneumatici.giro(x.gomme,circuito.metri,circuito.metri,k.piove,k.termico,k.sospensione);
    }else{
     auto es=pneumatici.giro(x.gomme,circuito.metri,circuito.metri,false,0);
     x.scala=coefficienteCurva(1000,es);
    }
   }
   x.ultimo=e.istante;
   if(a.arrivo){x.arrivo=e.istante;continue;}
   auto& s=x.pista;s.pos=float(a.distanza-a.giro*circuito.metri);
   // b24ac..b24ec: al passaggio con indicatore zero programma il guasto.
   if(x.perditaGiro>0 && round(x.residuoMotore)==0 && x.rischio){
    auto& guasto=x.rischio->guasto;
    int punto=rng.estrai(1000,circuito.metri-1000);
    if(guasto.giro!=a.giro || punto<guasto.punto)guasto={a.giro,punto};
   }
   if(x.ramo708){
    auto& r=*x.rischio;r.penalita=false;
    int soglia=x.ramo708->soglia(x.indice30,x.mediaAli,x.campo14,x.condizioni&&x.condizioni->piove,x.gomme.pioggia);
    r.errore.punto=puntoEvento(soglia,circuito.metri,rng);
   }else if(x.rischio)x.rischio->nuovoGiro(circuito.metri,x.condizioni&&x.condizioni->piove,rng,x.campo14);
   s.indice=0;s.fine=0;s.freno=0;
   if(!x.corsia&&a.piano.coda.front().giro==a.giro){
    bool acqua=x.condizioni&&x.condizioni->piove;
    if(x.boxGestito){
     gara.sostaGestita(e.id,*x.boxGestito,x.gomme,acqua,rng);
     if(!x.gomme.pioggia)x.slick=x.gomme.tipo;
    }else{
     gara.entra(e.id,acqua?3:2,rng);x.gomme={acqua?5:x.slick,100,0,acqua};
    }
    s.riserva=a.piano.riserva;x.scala=1000;
   }
   if(x.condizioni)x.scala=x.condizioni->coeff(pneumatici,x.gomme,circuito.metri,a.giro,giri);
  }
  tempo+=dt;
 }
};
}
