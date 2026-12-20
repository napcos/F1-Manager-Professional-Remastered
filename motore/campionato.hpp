#pragma once
#include "rientro.hpp"
#include <set>
namespace officina {
using Soldi=std::int64_t;
struct Obiettivo {
 int gare=0,minimo=0,disputate=0,punti=0;
 bool perso=false;
 void aggiorna(int n){
  if(gare<=0||perso)return;
  punti+=n;
  if(++disputate==gare){
   perso=punti<minimo;
   gare=minimo=disputate=punti=0;
  }
 }
};
struct Totali {
 int punti=0,vittorie=0,pole=0,veloci=0,ritiri=0,titoli=0;
 std::array<int,18> gp{};
};
struct Corridore:Totali {
 int squadra=0,partenze=0,arrivi=0,campoC0=0,campoB0=0;
 Soldi perPunto=0,perTitolo=0;
 std::array<int,18> posizione{};
};
inline void prestazione(Corridore& p,int n,bool fermo,int livello,Sequenza& rng){
   if(n==10){p.campoC0+=rng.estrai(8,15);}
   else if(n==6)p.campoC0+=rng.estrai(4,10);
   else if(n==4)p.campoC0+=rng.estrai(2,7);
   else if(n)p.campoC0+=rng.estrai(1,4);
   else if(fermo){p.campoC0-=rng.estrai(8,15);}
   else if(livello>=6)p.campoC0-=rng.estrai(4,6);
   p.campoC0=std::clamp(p.campoC0,0,100);p.campoB0=std::min(100,p.campoB0+2);
}
struct Reparto {
 Soldi responsabile=0,titolo=0;
 std::array<std::pair<int,int>,5> gruppi{};
 Soldi tariffa()const{
  Soldi x=responsabile;
  for(auto [n,prezzo]:gruppi)x+=Soldi(n)*prezzo;
  return x;
 }
};
struct Conto {
 Soldi qualifiche=0,gara=0,piloti=0,staff=0,titoli=0;
 Soldi saldo()const{return qualifiche+gara-piloti-staff-titoli;}
};
struct Scuderia:Totali {
 int livello=1;
 bool gestita=false,blocco=false;
 std::array<Obiettivo,4> sponsor{};
 std::array<Reparto,5> reparti{};
 std::array<Conto,18> conti{};
 Soldi cassa=0;
};
struct RigaGP {
 int id;
 bool fermo=false,flag70c=false,flag6a0=true,flag6e0=true;
};
struct Campionato {
 std::array<int,6> scala;
 std::map<int,Corridore> piloti;
 std::map<int,Scuderia> squadre;
 std::vector<int> ordineTeam;
 int turno=0,campione=0,costruttore=0;
 template<class T> static std::vector<int> classifica(const std::map<int,T>& dati,std::vector<int> ordine={}){
  if(ordine.empty())for(auto& x:dati)ordine.push_back(x.first);
  std::stable_sort(ordine.begin(),ordine.end(),[&](int a,int b){return dati.at(a).punti>dati.at(b).punti;});
  return ordine;
 }
 void chiudi(int gp,const std::vector<RigaGP>& gara,const std::vector<RigaGP>& qualifica,
             int veloce,Sequenza& rng,bool alternativa=false){
  if(gp!=turno+1||gp>17||gara.size()<6||qualifica.empty())throw std::invalid_argument("Sessione");
  auto valida=[&](const auto& righe){
   std::set<int> ids;
   for(auto r:righe)
    if(!ids.insert(r.id).second||!piloti.count(r.id)||!squadre.count(piloti.at(r.id).squadra))
     throw std::invalid_argument("Partecipante");
   return ids;
  };
  auto ids=valida(gara);valida(qualifica);
  if(veloce&&!ids.count(veloce))throw std::invalid_argument("Giro veloce");
  if(ordineTeam.empty())for(auto& x:squadre)ordineTeam.push_back(x.first);
  if(std::set<int>(ordineTeam.begin(),ordineTeam.end()).size()!=squadre.size()||ordineTeam.size()!=squadre.size())
   throw std::invalid_argument("Squadre");
  for(int id:ordineTeam)if(!squadre.count(id))throw std::invalid_argument("Squadra");
  // 48EDB salta al massimo un elemento per ogni posizione a punti.
  std::array<int,6> vincitori{};
  size_t j=0;
  for(auto& id:vincitori){
   if(j<gara.size()&&gara[j].flag70c)++j;
   if(j>=gara.size())throw std::invalid_argument("Ordine incompleto");
   id=gara[j++].id;
  }
  turno=gp;
  for(size_t k=0;k<6;k++){
   auto& p=piloti.at(vincitori[k]);auto& t=squadre.at(p.squadra);
   p.gp[gp]+=scala[k];p.punti+=scala[k];t.gp[gp]+=scala[k];t.punti+=scala[k];
  }
  if(gp==17){
   for(auto& [id,p]:piloti)if(!campione||p.punti>=piloti.at(campione).punti)campione=id;
   for(int id:ordineTeam)if(!costruttore||squadre.at(id).punti>=squadre.at(costruttore).punti)costruttore=id;
   auto& p=piloti.at(campione);p.titoli++;squadre.at(costruttore).titoli++;
   auto& t=squadre.at(p.squadra);
   if(t.gestita)t.conti[gp].titoli+=p.perTitolo;
   auto& tc=squadre.at(costruttore);
   if(tc.gestita)for(auto& rep:tc.reparti)tc.conti[gp].titoli+=rep.titolo;
  }
  int posto=0;
  for(size_t i=0;i<gara.size();i++){
   auto r=gara[i];auto& p=piloti.at(r.id);auto& t=squadre.at(p.squadra);
   bool arriva=!r.fermo&&(alternativa||r.flag6a0);
   p.posizione[gp]=(!r.flag70c&&arriva)?++posto:-1;
   p.partenze+=!t.gestita||(!alternativa&&!t.blocco);
   p.arrivi+=arriva;
   if(r.id==qualifica.front().id){++p.pole;++t.pole;}
   if(r.id==veloce){++p.veloci;++t.veloci;}
   int n=p.gp[gp];
   if(n==10){++p.vittorie;++t.vittorie;}
   else if(!n&&r.fermo){++p.ritiri;++t.ritiri;}
   prestazione(p,n,r.fermo,t.livello,rng);
   if(t.gestita&&!r.flag70c){
    auto& conto=t.conti[gp];
    if(!r.fermo)conto.gara+=15000*Soldi(gara.size()+1-i);
    if(i<6){
     conto.piloti+=p.perPunto*scala[i];
     for(auto& rep:t.reparti)conto.staff+=rep.tariffa()*scala[i];
    }
   }
  }
  for(size_t i=0;i<qualifica.size();i++){
   auto r=qualifica[i];auto& t=squadre.at(piloti.at(r.id).squadra);
   if(t.gestita&&!r.fermo&&!r.flag70c&&r.flag6e0)
    t.conti[gp].qualifiche+=5000*Soldi(qualifica.size()+1-i);
  }
  for(auto& [id,t]:squadre)if(t.gestita){
   for(auto& contratto:t.sponsor)contratto.aggiorna(t.gp[gp]);
   t.cassa+=t.conti[gp].saldo();
  }
 }
};
}
