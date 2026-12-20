#pragma once
#include "assetto.hpp"
namespace officina {
struct Rendimento {
 int b8,bc,c0;
 static Rendimento leggi(const Bytes& file,int id){
  check(file.size()==59*568&&id>=1&&id<=59,"Pilota");
  int p=(id-1)*568;
  return {int(le(file,p+184)),int(le(file,p+188)),int(le(file,p+192))};
 }
 int indice()const{
  for(int x:{b8,bc,c0})check(x>=0&&x<=100,"Attributo");
  return (60*b8+30*bc+10*c0)/100;
 }
 int curva(int giro,int giri)const{
  check(giri>0&&giro>=0&&giro<=giri,"Giro");
  float calo=float((100-indice())*200.L/(100.L*giri));
  return int(1000.L-max(1,giro)*static_cast<long double>(calo));
 }
};
struct Condizioni {
 Rendimento pilota;
 int sospensione=9,termico=0;
 bool piove=false;
 int coeff(const Pneumatici& gomme,const Treno& t,int metri,int giro,int giri)const{
  check(sospensione>=1&&sospensione<=17,"Sospensione");
  auto copia=t;
  auto effetto=gomme.giro(copia,metri,metri,piove,termico,sospensione);
  return coefficienteCurva(pilota.curva(giro,giri),effetto,sospensione);
 }
};
}
