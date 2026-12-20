#pragma once
#include "officina.hpp"
#include <array>
#include <algorithm>
#include <optional>
namespace officina {
struct Progetto { int p50=0,p58=0,p5c=0,lunghezza=0; };
struct Elemento {int grammi; Progetto progetto;};
struct DatiAuto {
 std::array<std::optional<Elemento>,17> parti{};
 int kgPilota=0,cmPilota=0,extra=0,richiesta=0,regolazione=0;
};
struct Risultato {
 int massa=0,disponibile=0,margine=0,indice20=0,indice24=0,indice28=0,indice30=0;
 std::optional<int> abitacolo;
};
inline int arrotonda(float x){return int(x)+(x-int(x)>=0.5f);}
inline Risultato calcola(const DatiAuto& a){
 Risultato r;
 std::array<Progetto,17> p{};
 r.massa=a.kgPilota*1000+a.extra;
 for(int i=1;i<=16;i++)if(a.parti[i]){
  p[i]=a.parti[i]->progetto;
  r.massa+=a.parti[i]->grammi;
 }
 if(a.cmPilota>0&&a.parti[11]){
  int centro=2000+10*a.cmPilota-1600;
  r.abitacolo=p[11].lunghezza<centro-6?1:p[11].lunghezza>centro+6?2:0;
 }
 auto v=[&](int i){return p[i].p50;};
 auto w=[&](int i){return p[i].p58;};
 r.disponibile=(v(15)+2*v(16))/3;
 r.margine=r.disponibile-a.richiesta;
 int s=14*(17-a.regolazione);
 for(int i:{14,2,11,16,15,13,12,6,3})s+=p[i].p5c;
 r.indice30=std::clamp(s/10,0,100);
 r.indice20=arrotonda((11*w(14)+18*w(11)+11*w(13)+22*w(2)+7*w(15)+15*w(16)+16*w(3))*.01f);
 r.indice24=arrotonda((20*v(14)+15*v(11)+35*v(13)+30*v(2))*.01f);
 float fattore=float(.4-.004*v(15));
 float somma=float(15*v(12)+15*v(16)+40*v(13)+30.L*v(3)*fattore);
 r.indice28=arrotonda(somma*.01f);
 return r;
}
inline int correggiExtra(const DatiAuto& a,int soglia){
 if(a.extra<=0)return a.extra;
 return std::max(0,soglia-(calcola(a).massa-a.extra-a.kgPilota*1000));
}
}
namespace officina {
// Gli attributi geometrici sono del progetto, la massa è del singolo pezzo.
inline DatiAuto daScorte(const Scorte& s,Luogo autoScelta,
 const std::map<int,int>& masse,const std::map<int,Progetto>& progetti,DatiAuto parametri){
 parametri.parti={};
 for(int tipo=1;tipo<=16;tipo++){
  int id=s.montato(autoScelta,tipo);
  if(!id)continue;
  const auto& pezzo=s.leggi(id);
  Progetto dati{};
  if(pezzo.progetto>0)dati=progetti.at(pezzo.progetto);
  parametri.parti[tipo]=Elemento{masse.at(id),dati};
 }
 return parametri;
}
}
