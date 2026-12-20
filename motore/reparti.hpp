#pragma once
#include "evoluzione.hpp"
namespace officina {
// C7F78, C7E80, E521E e B385A. La media è troncata prima della moltiplicazione.
inline int effettoAssemblaggio(const int* fasce,int edifici){
 int n=0,punti=0;
 for(int k=0;k<5;k++){
  n+=fasce[k];
  punti+=(k+1)*fasce[k];
 }
 int media=n?punti/n:0;
 int sedi=std::max(1,edifici);
 int carenza=std::max(0,5*sedi-n)*5/sedi;
 return 10-3*media+carenza-5*(edifici-1);
}

struct ClimaReparto {
 int motivazione,soddisfazione,pressione;
 bool valido()const{
  return motivazione>=1&&motivazione<=100&&soddisfazione>=1&&soddisfazione<=100&&pressione>=0&&pressione<=57;
 }
 // F1.EXE 49DD3–4A09B. L'ordine conta quando si attraversano le soglie.
 void dopoGara(int livello,int capo,int tratto,int insuccessi,Sequenza& rng){
  if(!capo)pressione-=10;
  else if(capo>livello+1)pressione+=tratto<3?5:3;
  else if(capo<=livello)pressione-=5;
  pressione=std::clamp(pressione,0,57);
  for(int i=0;i<insuccessi;i++)motivazione-=rng.estrai(4,8);
  if(pressione>45)soddisfazione-=rng.estrai(3,6);
  if(pressione<12)soddisfazione+=rng.estrai(3,6);
  soddisfazione=std::clamp(soddisfazione,1,100);
  if(soddisfazione>80)motivazione+=rng.estrai(3,6);
  if(soddisfazione<20)motivazione-=rng.estrai(3,6);
  motivazione=std::clamp(motivazione,1,100);
 }
};
}
