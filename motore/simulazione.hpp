#pragma once
#include "galleria.hpp"
namespace officina {
struct Profilo {
 std::array<int,23> serie184{};
 std::array<int,25> serie500{};
 float campo54=25;
};
inline float effettoR(float r){
 return float(r<=20?15-.5*r:r<=50?5-(r-20)*.3333:-5-(r-50)*.3);
}
inline float effettoC(float c){
 return float(c<=20?.5*c-20:c<=50?(c-20)*.6666-10:(c-50)*.2+10);
}
inline Profilo applica(Profilo p,const Lettura& t){
 const float r=effettoR(t.resistenza),c=effettoC(t.carico);
 auto& v=p.serie184;
 int nr=std::count_if(v.begin(),v.end(),[](int x){return x>160;});
 int nc=std::count_if(v.begin(),v.end(),[](int x){return x>120&&x<180;});
 float dr=nr?r/(100*nr):0,dc=nc?c/(200*nc):0;
 float fr=1+dr,fc=1+dc;
 int meta=nc/2;
 for(auto& x:v){
  const int base=x;
  if(base>160){x+=int(double(base)*fr)-base;fr+=dr;}
  if(base>120&&base<180){
   x+=int(double(base)*fc)-base;
   fc+=dc;
   if(--meta==0)dc=-dc;
  }
 }
 std::sort(v.begin()+1,v.end());
 const float fattore=float(1.L+c*static_cast<long double>(.01f));
 for(auto& x:p.serie500)if(x>120)x=int(float(x)*fattore);
 return p;
}
inline void pilota(Profilo& p,int a,int b){
 if(a<0||a>100||b<0||b>100)throw std::invalid_argument("Attributi pilota");
 const float indice=(80*a+20*b)*.0001f;
 p.campo54=float(15+10.*indice);
 for(auto& x:p.serie500)if(x)x+=arrotonda(float(x*(1./300)*indice*20));
}
inline int fattoreMassa(int grammi,int campo40,bool attivo=true){
 if(!attivo)return 1000;
 if(grammi<0||campo40<0)throw std::invalid_argument("Massa o carico negativi");
 auto massa=grammi+750LL*(campo40/10000);
 return int(930.L+(massa-700000)*static_cast<long double>(.0004666666791308671f));
}
}
