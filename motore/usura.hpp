#pragma once
#include "officina.hpp"
#include <algorithm>
#include <array>
namespace officina {
struct Sequenza {
 std::uint32_t stato;
 int estrai(int a,int b){
  stato=stato*1103515245u+12345u;
  int r=(stato>>16)&32767;
  return std::min(b,a+r*(b-a+1)/32767);
 }
};
struct Stato {
 int limite, consumo;
 float residuo;
 int indicatore() const {return int(residuo);}
 void avanza(Sequenza& s){
  if(limite<=0||consumo<0||consumo>limite)throw std::invalid_argument("Durata non valida");
  consumo+=std::min(limite-consumo,1000*s.estrai(300,500));
  float perso=float(100.L*consumo/limite);
  residuo=100.f-perso;
 }
};
using Vettura=std::array<Stato,17>;
struct Eventi {
 std::array<int,8> parziali;
 std::array<int,4> totali;
 int danni(Vettura& v,Sequenza& s)const{
  int n=s.estrai(2,4);
  for(int i=0;i<n;++i){
   auto& p=v.at(parziali.at(s.estrai(0,7)));
   p.residuo=float(std::max(0,p.indicatore()-s.estrai(30,70)));
  }
  return n;
 }
 // Il chiamante deve avere già verificato le condizioni dell'evento.
 int guasto(Vettura& v,Sequenza& s)const{
  int tipo=totali.at(s.estrai(0,3));
  v.at(tipo).residuo=0;
  return 100+tipo;
 }
};
}
namespace officina {
inline bool cicloMotore(Stato& p,int scarto,int posizione){
 if(p.limite<=0||scarto<0||posizione<0||posizione>132||p.residuo<=0)
  throw std::invalid_argument("Parametri motore fuori dominio");
 int perdita=scarto?std::min(scarto,99):std::min(posizione,132-posizione);
 float durata=float((100-perdita)*static_cast<long double>(float(p.limite))*0.01);
 p.residuo=float(double(p.residuo-100.L/(durata/250.L)));
 return p.indicatore()<=0;
}
}
