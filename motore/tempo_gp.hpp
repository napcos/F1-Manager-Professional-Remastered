#pragma once
#include "crono.hpp"
namespace officina {
struct TempoGP {
 Meteo meteo;
 int ultimo=-1;
 int aggiorna(Crono& corsa,const map<int,int>& ruoli,int orologio){
  int i=Meteo::indice(orologio);
  if(i<ultimo)throw invalid_argument("Orologio arretrato");
  int soste=0;
  while(ultimo<i){
   soste+=corsa.aggiornaMeteo(meteo,ultimo+1,ruoli);
   ++ultimo;
  }
  return soste;
 }
};
}
