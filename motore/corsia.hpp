#pragma once
#include "box.hpp"
namespace officina {
struct Corsia {
 int metri,ingresso,lunghezza,piazzola,da,a,limite;
 enum Fase {pista,pronti,entrata,servizio,uscita};
 Fase fase=pista;
 double inizio=0;
 int giro=0,soste=0,tempo=0;
 optional<Manuale> manuale;
 Corsia(const Bytes& exe,const Bytes& tr,int gp,int posto){
  check(gp>=1&&gp<=17&&posto>=1&&posto<=12&&tr.size()==17*156496&&exe.size()==2128586,"Dati corsia");
  auto f=[&](int addr){return int(le(tr,(gp-1)*156496+addr-0xcb6cc));};
  metri=f(0xcb7e8);int id=f(0xf19d4);
  check(metri>2000&&metri<=30000&&id>=1&&id<=17,"Tracciato");
  int origine=le(exe,0x1ee600+0xfbd0+4*id);
  ingresso=(f(0xf18d0)+metri-origine)%metri;
  lunghezza=f(0xf18dc);piazzola=f(0xf19d4+4*posto);
  da=f(0xf1a14);a=f(0xf1a18);limite=id==1?80:120;
  check(ingresso>=0&&ingresso<metri&&lunghezza>0&&lunghezza<metri&&piazzola>0&&piazzola<lunghezza&&da<a,"Geometria");
 }
 bool dentro()const{return fase>=entrata;}
 bool limitata(double dist)const{
  int p=int(dist-inizio);
  return dentro()&&p>da&&p<a;
 }
 void aggiorna(int n,const Sosta& s,double dist){
  if(fase==uscita&&dist>=inizio+lunghezza)fase=pista;
  if(!dentro()){
   fase=pista;
   if(s.giro!=999&&n>=s.avviso&&n<=s.giro){
    fase=pronti;giro=s.giro;inizio=double(giro)*metri+ingresso;
    if(dist>=inizio)fase=entrata;
   }
  }
 }
};
}
