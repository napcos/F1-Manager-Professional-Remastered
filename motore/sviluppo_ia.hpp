#pragma once
#include "stagione.hpp"
namespace officina {
struct SviluppoIA {
 struct Reparto {int livello,massa;};
 std::map<int,Reparto> reparti;
 int tetto(const Bytes& b,const Norme& n)const{
  check(b.size()==2128586,"Edizione");
  int totale=0;
  for(auto [tipo,peso]:std::map<int,int>{{14,20},{11,5},{13,100},{2,30},{3,30},{12,5},{15,10}}){
   int indice=le(b,0x1ee600+0xcc40+4*tipo),somma=0;
   check(indice>=0&&indice<9,"Indice");
   for(int j=0;j<3;j++){
    int p=0x1ee600+4*indice+36*j;
    int a=le(b,p+0xcfa0),z=le(b,p+0xd00c),v=n.limiti.at(tipo)[j];
    check(z>a,"Intervallo");
    int q=v>=z?100000:int(float((v-a)/((z-a)*(long double)1e-5)));
    somma+=q*Misure{15,50,35}[j];
   }
   totale+=peso*std::max(0,somma/100000);
  }
  return totale/200;
 }
 // Punti di lavoro, separati dalla cassa. La quota non ripartita è
 // consumata dal ciclo anche se non basta per un intervento ulteriore.
 struct Registro {
  int inizio=0,ricarica=0,quota=0,massa=0,carico=0,rischio=0,resistenza=0,avanzo=0;
 };
 static int ciclo(TecnicaIA& t,Reparto& r,int minimo,int massimo,Sequenza& s,Registro* registro=nullptr){
  check(r.massa>=minimo&&minimo>0,"Massa iniziale sotto il minimo");
  int prima=t.residuo;
  int quota=t.consuma(r.livello,s),resto=quota;
  Registro locale;
  auto& log=registro?*registro:locale;
  log.quota+=quota;
  log.ricarica+=t.residuo-prima+quota;
  auto fattore=[](int k){return float(k*.00625)*(1.f/3);};
  for(int passi=0;resto>=3;passi++){
   check(passi<1024,"Ciclo senza avanzamento");
   int k=s.estrai(0,2);
   if(4*k<=resto){
    auto massa=[&]{return int((long double)r.massa*(1-fattore(k)));};
    while(k&&massa()<minimo)--k;
    r.massa=massa();resto-=4*k;log.massa+=4*k;
   }
   k=s.estrai(1,2);
   if(3*k<=resto){t.carico=std::min(float(massimo),t.carico*(1+fattore(k)));resto-=3*k;log.carico+=3*k;}
   k=s.estrai(0,2);
   if(3*k<=resto){t.rischio*=1+fattore(k);resto-=3*k;log.rischio+=3*k;}
   k=s.estrai(1,2);
   if(5*k<=resto){t.resistenza*=1-fattore(k);resto-=5*k;log.resistenza+=5*k;}
   float delta=float(double((r.livello+6)*(1.f/12))*.625)*(1.f/3);
   if(t.resistenza-delta>=t.carico*.5f)t.resistenza-=delta;
  }
  log.avanzo+=resto;
  return quota;
 }
 std::map<int,int> mese(Stagione& st,const Bytes& b,Sequenza& s){
  const auto& n=st.norme.value().attuali();
  check(n.anno==st.anno,"Confermare le norme prima del ciclo");
  int limite=tetto(b,n);
  std::map<int,int> esito;
  for(int id:st.mondiale.ordineTeam){
   if(st.mondiale.squadre.at(id).gestita||!reparti.count(id))continue;
   esito[id]=ciclo(st.tecnica.dati.at(id),reparti.at(id),n.minimo,limite,s);
  }
  return esito;
 }
};
}
