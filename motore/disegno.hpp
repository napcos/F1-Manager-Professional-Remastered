#pragma once
#include "tecnici_ia.hpp"
#include <cmath>
#include <cstring>
namespace officina {
struct Disegno {
 int giorni,costo;
 static Disegno preventivo(const Bytes& b,int slot,int livello,float reparto,int x,int y,bool singolo=false){
  check(b.size()==2128586&&slot>=0&&slot<9&&livello>=1&&livello<=5&&reparto>0&&reparto<=10&&x>=0&&x<=1000&&y>=0&&y<=1000,"Parametri disegno");
  int p=0x1ee600+slot*4;
  auto coeff=[&](int off){float v;auto u=le(b,p+off);memcpy(&v,&u,4);return (long double)v;};
  int base=le(b,p+0xd348),costo=le(b,p+0xd36c);
  if(singolo){
   check(y==0,"Un solo parametro");
   base+=int(x*coeff(0xcccc));costo+=int(x*coeff(0xcd38));
  }else{
   base+=int(x*coeff(0xcc84)+y*coeff(0xcca8));
   costo+=int(x*coeff(0xccf0)+y*coeff(0xcd14));
  }
  float tempo=float(base*((long double)reparto+3.5L-.5L*livello)*.5L);
  return {int(std::round(tempo)),costo};
 }
};
}
namespace officina {
struct Cantieri {
 struct Lotto{int tipo=0,residuo=0,ore=0;};
 std::array<Lotto,24> lotti{};
 std::array<Soldi,5> spese{};
 // Chiamare dopo la conferma e la verifica di ammissibilità.
 void conferma(Scuderia& team,int lotto,int tipo,int percentuale){
  check(lotto>=1&&lotto<=24&&tipo>=1&&tipo<=5&&percentuale>=0&&percentuale<=100,"Cantiere");
  auto& l=lotti.at(lotto-1);
  check(!l.tipo,"Occupato");
  int costo=std::array<int,5>{5000000,8000000,11000000,4000000,2000000}[tipo-1];
  int base=std::array<int,5>{179,239,299,149,119}[tipo-1];
  int extra=(base+1)*percentuale/100;
  l={tipo,base+extra,24*base+extra};
  team.cassa-=costo;spese[tipo-1]+=costo;
 }
};
}
