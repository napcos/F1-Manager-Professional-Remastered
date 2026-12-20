#pragma once
#include "usura.hpp"
#include <array>
#include <algorithm>
namespace officina {
inline int casuale(Sequenza&,int);
struct Sosta {int giro=999,avviso=998,carico=0,treno=-1;};
struct Piano {
 std::array<Sosta,4> coda{};
 int riserva=0,treno=1,numero=0;
 void emergenzaIA(){if(riserva<=0)riserva=150000;}
 bool meteo(int pilota,int giro,int stato,int prima,int dopo,bool abilitato=true){
  if(pilota!=1&&pilota!=2)throw std::invalid_argument("Pilota");
  if(!abilitato||!((prima==2&&dopo==3)||(prima==3&&dopo==2))||
     stato<0||stato==2||stato==3||coda[0].giro-giro<=pilota+2)return false;
  std::move_backward(coda.begin(),coda.end()-1,coda.end());
  coda[0]={giro+pilota,giro+pilota-1,0};
  return true;
 }
 int esegui(int giro,int tempo,Sequenza& rng){
  if(coda[0].giro!=giro||giro==999)throw std::invalid_argument("Sosta non prevista");
  riserva+=coda[0].carico;
  treno=tempo==3?10:1;
  std::move(coda.begin()+1,coda.end(),coda.begin());
  coda.back()={1,0,0};
  numero++;
  return 800+casuale(rng,550);
 }
};
inline int casuale(Sequenza& s,int scala){
 s.stato=s.stato*1103515245u+12345u;
 return int((s.stato>>16)&32767)*scala/32767;
}
inline int dose(int giri,int metri,int dato196,int dato3320,int soste){
 if(giri<1||giri>200||metri<100||metri>30000||dato196<0||dato196>100||dato3320<0||dato3320>100||soste<1||soste>2)
  throw std::invalid_argument("Dati carburante");
 float x=float(dato196*.01L*43);
 int t=int((20+x)*.5f);
 int coeff=55+t/4-(dato3320-40)/3;
 for(int litri=1;litri<=10000;litri++){
  float distanza=float(litri/(coeff*.01));
  if(int(distanza/(metri*static_cast<long double>(.001f)))>giri)
   return (litri-1)*10000/(soste+1);
 }
 throw std::overflow_error("Autonomia");
}
inline Piano pianifica(int giri,int metri,int dato196,int dato3320,Sequenza& rng){
 int n=rng.estrai(1,3)==1?1:2;
 Piano p;p.riserva=dose(giri,metri,dato196,dato3320,n);
 for(int i=1;i<=n;i++){
  int g=i*(giri/(n+1))+casuale(rng,10)-5;
  p.coda[i-1]={g,g-1,p.riserva};
 }
 return p;
}
}
namespace officina {
inline bool finestraSorpasso(float velocita,float rivale,float distacco,float zona,bool consenso){
 if(!consenso||(zona>=0&&zona<70))return false;
 float delta=float((double(velocita)-rivale)*0.2777777);
 return distacco>=7.5f&&distacco<=10+static_cast<long double>(delta)*3.6*.35;
}
// Ramo IA in movimento. Il chiamante fornisce il valore accumulato prima di b20e3.
inline int sogliaIA(int base,float parametro,int valore73c,bool pioggia,Sequenza& s){
 return int(base+(100.-parametro)*.5)+25+6*std::clamp(valore73c,-5,5)
        +(pioggia?13:0)+s.estrai(1,20);
}
inline int puntoEvento(int soglia,int metri,Sequenza& s){
 if(metri<2000||metri>30000)throw std::invalid_argument("Circuito");
 if(s.estrai(1,10000)>=soglia)return -1;
 return s.estrai(1000,metri-1000);
}
}
