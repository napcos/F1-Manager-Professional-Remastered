#pragma once
#include "vettura.hpp"
#include <cmath>
#include <cstring>
#include <string>
namespace officina {
struct Lettura {
 float carico,resistenza;
 int graficoResistenza,graficoStabilita;
 // Ordine dei due campi della vettura +0x08, +0x0c
 std::array<int,2> ali,telaio,insieme;
};
class Galleria {
 float pesoR,pesoC;
 double scalaR,scalaC,extra08,extra0c;
 template<class T> static T dato(const std::string& b,size_t off){
  T x;std::memcpy(&x,b.data()+0x1ee600+off,sizeof x);return x;
 }
public:
 explicit Galleria(const std::string& b){
  if(b.size()!=2128586)throw std::invalid_argument("Edizione non riconosciuta");
  pesoR=dato<float>(b,0xf594);pesoC=dato<float>(b,0xf598);
  scalaR=dato<double>(b,0x4728);scalaC=dato<double>(b,0x4774);
  extra08=dato<double>(b,0x4760);extra0c=dato<double>(b,0x4754);
  if(pesoR!=20||pesoC!=30||scalaR!=1.11111||scalaC!=2.222222||
     !(extra08>2&&extra08<2.3&&extra0c>1.7&&extra0c<1.8))
    throw std::invalid_argument("Coefficienti inattesi");
 }
 Lettura prova(const Risultato& r,int a,int b)const{
  if(a<0||a>90||b<0||b>90)throw std::invalid_argument("Angolo fuori intervallo");
  auto curva=[&](int i){return float((45-std::abs(i-45))*scalaC);};
  float x=curva(a),y=curva(b);
  float contributo=float((x*50.L+y*50.L)*.01*float(pesoC*2*.01));
  float c=std::clamp((r.indice24+r.indice28)*.5f-pesoC+contributo,0.f,100.f);
  float inc=float((float(a*scalaR)*50.L+float(b*scalaR)*50.L)*.02*float(pesoR*2*.01));
  float d=std::clamp(r.indice20-pesoR+inc,0.f,100.f);
  d+=float(std::max(0,b-45)*extra0c);
  d+=float(std::max(0,a-45)*extra08);
  float u=float(x*50.L*.01*float(pesoC*2*.01)),v=float(y*50.L*.01*float(pesoC*2*.01));
  return {c,d,int(std::min(d,100.f)*1000.),r.indice30*1000,
    {int(u),int(v)},{r.indice28,r.indice24},
    {int(r.indice28-pesoC+float(2*u)),int(r.indice24-pesoC+float(2*v))}};
 }
};
}
