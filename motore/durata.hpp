#pragma once
#include "rientro.hpp"
namespace officina {
inline int durataIniziale(int tipo,int qualita){
 if(qualita<1||qualita>5)throw std::invalid_argument("Qualita");
 int d=5-qualita;
 switch(tipo){
 case 1:case 10:return (4800-600*d)*1000;
 case 2:case 3:case 6:case 11:case 12:case 13:case 14:case 15:case 16:return (2400-300*d)*1000;
 case 4:return (1200-100*d)*1000;
 case 5:case 7:return (900-75*d)*1000;
 case 9:return 600000;
 default:throw std::invalid_argument("Durata non identificata");
 }
}
inline void utilizzo(Rientro& officina,Luogo autoScelta,Sequenza& s){
 CopiaGara giro(officina.s,autoScelta);
 for(int k=1;k<=16;k++)if(giro.id[k]){
  auto& p=officina.s.leggi(giro.id[k]);
  if(p.durata<=0)throw std::logic_error("Durata mancante");
  giro.v[k].limite=p.durata;
 }
 for(int k=1;k<=16;k++)if(giro.id[k])giro.v[k].avanza(s);
 officina.salva(giro);
}
}
