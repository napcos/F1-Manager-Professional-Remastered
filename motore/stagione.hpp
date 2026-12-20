#pragma once
#include <functional>
#include "reazione.hpp"
#include "regolamento.hpp"
#include "campionato.hpp"
namespace officina {
struct Contratto {
 int team=0,mesi=0,eta=0,compleanno=0,ruolo=0;
 int prossimo=0,durata=12,posto=0,secondario=0;
 Soldi stipendio=0,offerta=0,bonus=0,titolo=0;
 bool libero=false,ritiro=false,sostituire=false;
 int a8=0,b0=0,bc=0,b8=0,livello=0,anni=0,anzianita=0;
 int merito()const{return (40*a8+20*b0+15*bc+25*b8)/100;}
 bool disponibile()const{return !prossimo&&!ritiro&&!sostituire&&mesi<12;}
 void settembre(bool tecnico,Sequenza& s){
  int soglia=tecnico?48:30;
  if(eta<=soglia)return;
  int tiro=s.estrai(1,100);
  if(!ritiro&&tiro>=10*(eta-soglia))return;
  ritiro=true;sostituire=libero&&!prossimo;
 }
 void invecchia(bool tecnico,Sequenza& s){
  ++eta;
  if(tecnico){
   if(team){++anni;++anzianita;livello=std::min(5,livello+(s.estrai(1,100)<10));}
  }else if(s.estrai(1,100)<70){
   if(eta>31)bc-=s.estrai(10,15);
   bc=std::max(10,bc);
  }
 }
 void firma(int t,int slot,int n=12){
  if(prossimo||t<=0||n<=0)throw std::invalid_argument("Accordo");
  prossimo=t;posto=slot;durata=n;
 }
 bool scade(int mese){
  if(mesi>0)--mesi;
  if(secondario>0)--secondario;
  if(mesi)return false;
  if(!prossimo){team=0;libero=true;return false;}
  return mese==1;
 }
};
struct SponsorAnno {
 int stato=0,mesi=0,pagato=0;
 Soldi importo=0,ultimo=0;
 Soldi accredita(int anno){
  if(stato!=1||mesi<=10||pagato==anno)return 0;
  pagato=anno;ultimo=importo;return ultimo;
 }
};
struct Stagione {
 std::optional<Regolamento> norme;
 Sequenza sorteggioNorme{1};
 ReazioneIA tecnica;
 std::function<void(int,Contratto&,Corridore&,Sequenza&)> ricambio;
 Campionato mondiale{};
 int anno=1997,mese=1;
 std::map<int,Contratto> piloti,tecnici;
 std::map<int,std::array<SponsorAnno,85>> sponsor;
 std::map<int,std::array<Soldi,5>> gruppi;
 std::map<int,Soldi> iscrizione,incassi,paghe;
 std::map<int,Campionato> archivio;
 Scorte magazzino;
 std::vector<int> rimossi;
 std::map<int,std::array<int,2>> vetture;
 static int giorni(int anno,int mese){
  constexpr int gg[]={0,31,28,31,30,31,30,31,31,30,31,30,31};
  if(mese<1||mese>12)throw std::invalid_argument("Mese");
  return gg[mese]+(mese==2&&anno%4==0&&(anno%100!=0||anno%400==0));
 }
 // Il cambio di stagione non elimina matricole.
 void inventario(){rimossi.clear();}
 void capodanno(){
  auto& m=mondiale;
  if(m.turno!=17||archivio.count(anno))throw std::logic_error("Stagione incompleta o archiviata");
  if(norme){if(norme->attuali().anno!=anno)throw std::logic_error("Anno regolamento");norme->prepara(sorteggioNorme);tecnica.applica(norme->attuali(),norme->proposta(),m.ordineTeam,sorteggioNorme);}
  archivio.emplace(anno,m);++anno;paghe.clear();inventario();
  for(auto& [id,t]:m.squadre)if(t.gestita){
   int posto=1;
   for(auto& x:m.squadre)posto+=x.second.punti>t.punti;
   iscrizione[id]=100000+(12-posto)*30000;
   incassi[id]=0;
   for(auto& contratto:sponsor[id])incassi[id]+=contratto.accredita(anno);
   t.cassa+=incassi[id]-iscrizione[id];
  }
  for(auto& [id,t]:m.squadre){
   int titoli=t.titoli;
   static_cast<Totali&>(t)=Totali{};t.titoli=titoli;t.conti={};
  }
  for(auto& [id,p]:m.piloti){p.punti=0;p.gp={};p.posizione={};}
  m.turno=m.campione=m.costruttore=0;
 }
 void mercato(bool staff,Sequenza& s){
  auto& persone=staff?tecnici:piloti;
  auto ordine=mondiale.ordineTeam;
  if(ordine.empty())for(auto& x:mondiale.squadre)ordine.push_back(x.first);
  auto ai=[&](int t){return !mondiale.squadre.at(t).gestita;};
  int posti=staff?5:2;
  for(int t:ordine)if(ai(t))for(int r=1;r<=posti;r++)
   for(auto& [id,p]:persone)if(p.team==t&&p.ruolo==r&&p.disponibile()){
    if(s.estrai(1,100)<(staff?70:50))p.firma(t,r,staff?12*s.estrai(1,1):12);
    break;
   }
  if(!staff)std::stable_sort(ordine.begin(),ordine.end(),[&](int a,int b){
   return mondiale.squadre.at(a).livello>mondiale.squadre.at(b).livello;
  });
  for(int t:ordine)if(ai(t))for(int r=1;r<=posti;r++){
   bool occupato=false;
   for(auto& [id,p]:persone)if((p.team==t&&p.ruolo==r&&p.mesi>=12)||(p.prossimo==t&&p.posto==r))occupato=true;
   if(occupato)continue;
   Contratto* scelto=nullptr;int massimo=0;
   for(auto& [id,p]:persone)if(p.disponibile()){
    if(staff){if(p.ruolo==r)scelto=&p;}
    else if(p.merito()>massimo){massimo=p.merito();scelto=&p;}
   }
   if(scelto)scelto->firma(t,r,staff?12*s.estrai(1,1):12);
  }
 }
 void aggiorna(bool staff,Sequenza& s){
  auto& persone=staff?tecnici:piloti;
  for(auto& [id,p]:persone){
   bool entra=p.scade(mese);
   if(!p.mesi&&!staff)p.ruolo=0;
   if(entra){
    auto& t=mondiale.squadre.at(p.prossimo);
    if(!t.gestita){
     auto fattore=s.estrai(80,120);
     p.stipendio=staff?p.stipendio*fattore/100:p.stipendio/100*fattore;
    }else if(!staff&&p.offerta){
     p.stipendio=p.offerta;auto& a=mondiale.piloti.at(id);
     a.perPunto=p.bonus;a.perTitolo=p.titolo;
    }
    p.team=p.prossimo;p.ruolo=p.posto;p.mesi=p.durata;p.prossimo=0;p.libero=false;p.offerta=0;
   }
   if(!staff)mondiale.piloti.at(id).squadra=p.team;
  }
 }
 void avanza(Sequenza& s){
  if(mese==12){capodanno();mese=1;}else ++mese;
  for(bool staff:{false,true}){
   auto& persone=staff?tecnici:piloti;
   if(mese==9)for(auto& [id,p]:persone){
    p.settembre(staff,s);
    if(!staff&&p.sostituire&&ricambio)ricambio(id,p,mondiale.piloti[id],s);
   }
  }
  for(bool staff:{false,true}){
   auto& persone=staff?tecnici:piloti;
   for(auto& x:persone)if(x.second.compleanno==mese)x.second.invecchia(staff,s);
  }
  for(bool staff:{false,true}){
   if(mese==10)mercato(staff,s);
   aggiorna(staff,s);
  }
  vetture.clear();
  for(auto& [id,t]:mondiale.squadre){
   Soldi costo=0;
   for(auto& [n,p]:piloti)if(p.team==id&&p.ruolo>=1&&p.ruolo<=5){
    costo+=p.stipendio/12;
    if(p.ruolo<=2)vetture[id][p.ruolo-1]=n;
   }
   for(auto& x:tecnici)if(x.second.team==id)costo+=x.second.stipendio/12;
   if(t.gestita){
    for(auto g:gruppi[id])costo+=g/12;
    t.cassa-=costo;paghe[id]+=costo;
   }
  }
 }
};
}
