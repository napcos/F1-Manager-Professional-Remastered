#pragma once
#include "disc.hpp"
#include "simulazione.hpp"
#include <vector>
namespace officina {
struct Motore {
 array<int,23> v{},tempo{};
 Motore(const Bytes& b,int m,int variante){
  check(b.size()==33240&&m>=0&&m<10&&variante>=0&&variante<4,"Motore");
  for(int i=0;i<23;i++){
   auto p=m*3324+108+variante*800+i*4;
   v[i]=le(b,p);tempo[i]=le(b,p+400);
   if(i)check(v[i]>v[i-1]&&tempo[i]>tempo[i-1],"Curva non crescente");
  }
 }
 float accelera(float velocita,int dt)const{
  check(velocita>=0&&dt>0,"Parametri");
  if(velocita>=v.back())return v.back();
  int i=int(upper_bound(v.begin(),v.end(),int(velocita))-v.begin())-1;
  check(i>=0&&i<22,"Intervallo");
  float t=float(tempo[i]+dt+(static_cast<long double>(velocita)-v[i])*(tempo[i+1]-tempo[i])/(v[i+1]-v[i]));
  if(t>=tempo.back())return v.back();
  int j=int(lower_bound(tempo.begin()+1,tempo.end(),int(t))-tempo.begin())-1;
  return float(v[j]+(static_cast<long double>(t)-tempo[j])*(v[j+1]-v[j])/(tempo[j+1]-tempo[j]));
 }
};
struct Circuito {
 string nome;
 int metri,numero;
 array<int,25> tratto{},obiettivo{};
 Circuito(const Bytes& b,int id){
  check(b.size()==156496*17&&id>=0&&id<17,"Circuito");
  int p=id*156496;nome=name(b,p,32);metri=le(b,p+284);numero=1+le(b,p+296);
  check(numero>=1&&numero<=25&&metri>0,"Dimensioni");
  for(int i=0;i<numero;i++){
   tratto[i]=le(b,p+72+8*i);obiettivo[i]=le(b,p+76+8*i);
   check(tratto[i]>0&&obiettivo[i]>0,"Tratto");
  }
 }
};
struct Correzioni {
 int accelerazione=1000;
 array<int,4> fasce{1000,1000,1000,1000};
 int consumo=0;
 double ordine=1.;
 float varia(float prima,float dopo)const{
  int fascia=(dopo>100)+(dopo>200)+(dopo>300);
  float k=float(accelerazione*.001);
  k=float(k*ordine);
  k=float(k*fasce[fascia]*.001);
  return prima+(dopo-prima)*k;
 }
};
struct StatoPista {
 int riserva=0;
 float v=0,pos=0,freno=0;
 int indice=0,fine=0;
};
inline float soglia(float v,float target,float forza){
 check(forza>0,"Forza frenante");
 return float((v-target)*static_cast<long double>(v)/(12.L*forza));
}
inline void passo(StatoPista& s,const Motore& m,const Circuito& c,const Profilo& p,int dt=1,int scala=1000,const Correzioni& corr={}){
 check(dt>0&&s.indice>=0&&s.indice<c.numero,"Passo");
 if(!s.fine)s.fine=c.tratto[0];
 float target=float(p.serie500[s.indice]*double(scala)*.001);
 if(s.fine-s.pos>soglia(s.v,target,p.campo54)){
  s.freno=0;s.v=corr.varia(s.v,m.accelera(s.v,dt));
 }else{
  if(!s.freno)s.freno=p.campo54;
  s.v=float(s.v-dt*.036*s.freno);
  if(s.v<0)s.v=1;
 }
 float metri=float(dt*double(s.v)/360.);
 s.pos+=metri;
 s.riserva=int(float(s.riserva)-metri*corr.consumo);
 if(s.pos>s.fine&&s.indice+1<c.numero)s.fine+=c.tratto[++s.indice];
}
}
