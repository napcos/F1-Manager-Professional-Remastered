#pragma once
#include "eventi.hpp"
namespace officina {
struct Comandi {
 int squadra=0,stile=0,campo38=30,differenzaMotore=0;
 int curva(int scarto)const{return stile+6*std::clamp(scarto,-5,5);}
 int consumo(int dato196,int scarto)const{
  float a=float(dato196*.01*43);
  int x=int(std::max(0.f,(a+stile)*.5f+3*std::clamp(scarto,-5,5)));
  return dose(x,campo38,differenzaMotore);
 }
 static int dose(int x,int miscela,int differenzaMotore){
  return (int(55+x/4+miscela*(1./3)-10.)-differenzaMotore/3)/10;
 }
 static double fattore(int codice,bool compagno){
  return codice==1?.8:codice==3&&compagno?.2:1.;
 }
};
}
