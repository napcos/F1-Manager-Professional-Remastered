#pragma once
#include "officina.hpp"
#include <vector>
#include <algorithm>
namespace officina {
struct RegistroProve {
 struct Turno {int pilota,intelligenza;std::map<int,int> montati;};
 struct Accredito {int pilota,tipo,progetto,punti;};
 std::vector<Accredito> storico;
 std::map<std::pair<int,int>,int> totali;
 static Turno fotografa(const Scorte& s,Luogo autoScelta,int id,int intelligenza){
  if(id<=0||intelligenza<0||intelligenza>100)throw std::invalid_argument("Profilo");
  Turno t{id,intelligenza,{}};
  for(int tipo:{14,2,11,16,15,13,12,6,3}){
   int n=s.montato(autoScelta,tipo);
   if(n&&s.leggi(n).progetto>0)t.montati[tipo]=s.leggi(n).progetto;
  }
  return t;
 }
 void accredita(const Turno& t,int tipo,int punti){
  if(punti<=0)throw std::invalid_argument("Punti");
  int progetto=t.montati.at(tipo);
  auto& v=totali[{tipo,progetto}];
  punti=std::min(punti,160-v);
  if(punti<=0)return;
  storico.push_back({t.pilota,tipo,progetto,punti});v+=punti;
 }
};
}
