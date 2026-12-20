#pragma once
#include "sviluppo_ia.hpp"
#include "evoluzione.hpp"
#include "offerte.hpp"
namespace officina {
struct EsitoAuto {int posto;bool ritirata=false,flag70c=false;};
struct LivelloIA {
 std::map<int,float> continuo;
 SviluppoIA sviluppo;
 void dopoGP(Stagione& st,int id,EsitoAuto a,EsitoAuto b,Sequenza& rng){
  auto& t=st.mondiale.squadre.at(id);
  check(a.posto>=0&&b.posto>=0&&t.livello>=1&&t.livello<=9,"Dati squadra");
  auto& r=sviluppo.reparti.at(id);
  EvoluzioneIA e{};
  e.reale=continuo.emplace(id,float(t.livello)).first->second;
  int x=voto(a.posto,rng,a.ritirata,a.flag70c);
  int y=voto(b.posto,rng,b.ritirata,b.flag70c);
  e.dopoGP(x,y);
  continuo.at(id)=e.reale;
  t.livello=r.livello=e.livello;
 }
};
}
