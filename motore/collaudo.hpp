#pragma once
#include "disc.hpp"
#include "esperienza.hpp"
#include <cmath>
#include <set>
namespace officina {
struct Collaudo {
 using Turno=RegistroProve::Turno;
 static void sessione(RegistroProve& r,const Turno& t,bool secondaModalita,const std::set<int>& esclusi={}){
  for(auto [tipo,id]:t.montati)if(!esclusi.count(id))r.accredita(t,tipo,secondaModalita?2:3);
 }
 static void coppia(RegistroProve& r,const Turno& a,const Turno& b,const Bytes& exe,int livello){
  check(exe.size()==2128586&&livello>=0&&livello<=5,"Tecnico");
  int punti=le(exe,620032+0x13435+4*livello);
  check(punti==(livello?livello+1:0),"Tabella");
  if(!punti)return;
  for(auto [tipo,id]:a.montati)r.accredita(a,tipo,punti%2?1:punti/2);
  for(auto [tipo,id]:b.montati)r.accredita(b,tipo,punti/2);
 }
 static void ripartisci(RegistroProve& r,const std::map<int,std::set<int>>& ammessi,int punti){
  check(punti==8||punti==10,"Quota");
  for(auto& [tipo,ids]:ammessi)if(!ids.empty()){
   int quota=std::max(1,int(std::round(float(punti)/ids.size())));
   for(int id:ids)r.accredita({0,0,{{tipo,id}}},tipo,quota);
  }
 }
 static bool candidato(int punti,int usati,bool attivo,bool conforme,bool ultima){
  check(punti>=0&&punti<=160&&usati>=0&&usati<=160,"Esperienza");
  return attivo&&conforme&&ultima&&(punti-usati>=30||(punti==160&&punti>usati));
 }
};
}
