#pragma once
#include "duelli.hpp"
#include <vector>
namespace officina {
struct CopiaGara {
 Luogo autoScelta;
 std::array<int,17> id{};
 Vettura v{};
 int stato40=0,abilitazione=1;
 CopiaGara(const Scorte& s,Luogo l):autoScelta(l){
  for(int k=1;k<=16;k++){
   id[k]=s.montato(l,k);
   if(id[k]){
    auto& p=s.leggi(id[k]);
    v[k].residuo=float(p.condizione);v[k].consumo=p.consumo;
   }
  }
 }
 void esito(Partecipante& p,const Eventi& eventi,Sequenza& rng){
  if(p.flag6dc==1){eventi.danni(v,rng);p.flag6dc=200;}
  else if(p.flag6dc==2){
   if(v[9].indicatore()==0)p.flag6dc=100;
   else if(stato40!=3&&abilitazione)p.flag6dc=eventi.guasto(v,rng);
  }
 }
};
struct Rientro {
 Scorte& s;
 Tariffe tariffe;
 std::int64_t cassa;
 std::int64_t massimale=0;
 int percentuale=0;
 std::map<int,std::int64_t> spese{},scadenze{},dataPezzo{};
 void salva(const CopiaGara& c){
  for(int k=1;k<=16;k++)
   if(s.montato(c.autoScelta,k)!=c.id[k])throw std::logic_error("Montaggio cambiato");
  for(int k=1;k<=16;k++)if(c.id[k]){
   auto& p=s.pezzi.at(c.id[k]);
   p.condizione=c.v[k].indicatore();p.consumo=c.v[k].consumo;
  }
 }
 void fine(Partecipante& a,Partecipante& b,CopiaGara& prima,CopiaGara& seconda,
           const Eventi& e,Sequenza& rng,const CopiaGara* muletto=nullptr,bool ramo=true){
  if(ramo){
   prima.esito(a,e,rng);seconda.esito(b,e,rng);
   salva(prima);salva(seconda);if(muletto)salva(*muletto);
  }
  a.flag6dc=b.flag6dc=0;a.fermo=b.fermo=false;
 }
 std::int64_t ripara(int id,std::int64_t ora,bool conferma=true){
  auto& p=s.pezzi.at(id);
  if(p.condizione==100||p.luogo==Luogo::riparazione)return 0;
  auto costo=tariffe.lordo(p);
  if(p.tipo==9){
   if(percentuale<0||percentuale>100)throw std::invalid_argument("Copertura");
   auto base=massimale<0?costo:std::min(massimale,costo);
   auto coperto=std::int64_t(percentuale*static_cast<long double>(.01)*base);
   // 8473F viene eseguita prima del dialogo 12513.
   if(coperto>0&&massimale>0){
    massimale=std::max<std::int64_t>(0,massimale-costo);costo-=coperto;
   }
   if(!conferma)return 0;
   p.luogo=Luogo::riparazione;dataPezzo[id]=scadenze[id]=ora+720;
  }else p.consumo=0;
  cassa-=costo;spese[p.tipo]+=costo;p.condizione=100;
  return costo;
 }
 void automatico(std::int64_t ora,bool attivo){
  if(!attivo)return;
  // Nessuno scarto in base al costo. La matricola resta nelle scorte.
  for(auto& [id,p]:s.pezzi){
   if(!p.campo08&&p.campo0c==14&&p.condizione<100)ripara(id,ora);
  }
 }
 void calendario(std::int64_t ora,int modo,bool diretto){
  for(auto i=scadenze.begin();i!=scadenze.end();){
   if(i->second>ora){++i;continue;}
   auto istante=i->second;
   if(modo==3){i->second=ora+168;++i;continue;}
   auto& p=s.pezzi.at(i->first);
   if(p.luogo==Luogo::riparazione&&p.campo0c==14&&istante/24==dataPezzo.at(i->first)/24){
    dataPezzo.erase(i->first);p.condizione=100;p.consumo=0;p.luogo=diretto?Luogo::sede:Luogo::attesa;
   }
   i=scadenze.erase(i);
  }
 }
 void consegna(){
  for(auto& [id,p]:s.pezzi)
   if(p.tipo==9&&p.campo0c==14&&p.luogo==Luogo::attesa)p.luogo=Luogo::sede;
 }
};
}
