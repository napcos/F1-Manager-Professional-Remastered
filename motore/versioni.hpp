#pragma once
#include "collaudo.hpp"
#include "vettura.hpp"
#include <array>
namespace officina {
struct Versioni {
 // CE94, CE98, CE9C, CEA0 al netto dell'origine 239.
 using Assi=std::array<int,4>;
 struct Esito {Assi assi;int totale,usati,quota,costo;bool nuova;};
 static int scala(int asse){
  check(asse>=0&&asse<=160,"Cursore");
  return asse==160?100000:int(float(asse/(160*(long double)1e-5)));
 }
 static int massa(int tipo,int asse){
  static const std::map<int,std::pair<int,int>> limiti={
   {2,{2000,3000}},{3,{12000,14000}},{6,{28000,48000}},
   {11,{90000,120000}},{12,{11000,13000}},{13,{9000,11000}},
   {14,{3000,4000}},{15,{1000,2000}},{16,{10000,14000}}};
  auto [minimo,massimo]=limiti.at(tipo);
  return minimo+int((massimo-minimo)*(long double)1e-5*scala(asse));
 }
 static Progetto parametri(Assi v,int lunghezza){
  return {scala(v[0])/1000,scala(v[2])/1000,scala(v[1])/1000,lunghezza};
 }
 static int costo(const Assi& origine,const Assi& prova,int livello){
  check(livello>=1&&livello<=5,"Progettista");
  const float coeff[]={0,1.4f,1.3f,1.2f,1.1f,1.f};
  const int su[]={3,3,2,1},giu[]={1,1,5,4};
  int punti=0;
  for(int j=0;j<4;j++){
   int d=prova[j]-origine[j];
   punti+=int(std::round(std::abs(d)*coeff[livello]))*(d>0?su[j]:giu[j]);
  }
  return punti;
 }
 static Esito genera(Assi base,int tipo,int livello,int punti,int usati,int priorita,int cursore,
                     int limiteA,int limiteB,int obiettivoSerbatoio=100){
  check(Collaudo::candidato(punti,usati,true,true,true),"Soglia");
  check(priorita>=1&&priorita<=7&&cursore>=0&&cursore<=109&&livello>=1&&livello<=5,"Impostazioni");
  for(int v:base)check(v>=0&&v<=160,"Asse");
  check(limiteA>=0&&limiteA<=160&&limiteB>=0&&limiteB<=160,"Limiti");
  int percento=int(std::round(cursore*.9174311757087708f));
  int quota=int(std::round(float(percento*(long double).01*(punti-usati))));
  if(!quota)quota=punti-usati;
  int maschera=std::array<int,7>{1,2,4,7,3,6,5}[priorita-1];
  Assi v=base;
  auto tenta=[&](int j,int passo){
   auto p=v;p[j]+=passo;
   if(p[j]<0||p[j]>160||costo(base,p,livello)>quota)return false;
   v=p;return true;
  };
  while(maschera){
   if((maschera&1)&&!tenta(3,-1))maschera&=~1;
   if(maschera&2){
    int valore=v[0]*100/160+50;
    int verso=tipo==6?(valore>obiettivoSerbatoio?-1:valore<obiettivoSerbatoio?1:0):1;
    if(!verso||(verso>0&&v[0]>=limiteA)||!tenta(0,verso))maschera&=~2;
   }
   if((maschera&4)&&(v[1]>=limiteB||!tenta(1,1)))maschera&=~4;
  }
  if(costo(base,v,livello)+5<=quota)while(tenta(2,-1)){}
  int consumati=costo(base,v,livello);
  if(!consumati)return {base,160,160,quota,0,false};
  int riferimento=usati+consumati;
  if(punti==160&&punti-riferimento<3)riferimento=160;
  return {v,punti,riferimento,quota,consumati,true};
 }
};
}
