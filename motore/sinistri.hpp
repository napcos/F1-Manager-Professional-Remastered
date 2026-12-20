#pragma once
#include "crono.hpp"
namespace officina {
struct RegoleSinistri {
 Eventi eventi{};
 Tariffe tariffe{};
 explicit RegoleSinistri(const Bytes& b){
  check(b.size()==2128586,"Edizione ISO");
  size_t p=620032+0xb0506;
  for(int& i:eventi.parziali){i=le(b,p);p+=4;}
  for(int& i:eventi.totali){i=le(b,p);p+=4;}
  check(eventi.parziali==array<int,8>{2,3,5,14,16,11,12,13}&&eventi.totali==array<int,4>{4,9,1,10},"Tabella danni");
  memcpy(&tariffe.speciale,b.data()+0x1f217d,4);
  memcpy(&tariffe.percentuale,b.data()+0x1f2181,8);
  memcpy(&tariffe.fattore,b.data()+0x1f2189,4);
 }
};
}
