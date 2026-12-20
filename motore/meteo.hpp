#pragma once
#include <cmath>
#include "strategia.hpp"
namespace officina {
struct Meteo {
 int zona=0,vento=0;
 std::array<int,112> direzione{};
 int velocitaMonitor(Sequenza& s)const{return vento+4-s.estrai(0,8);}
 const char* bussola(int i)const{
  static constexpr const char* nomi[]={"","N","NE","E","SE","S","SW","W","NW"};
  int d=direzione.at(i);return d>=1&&d<=8?nomi[d]:"";
 }
 template<class Dati>
 static Meteo granPremio(const Dati& exe,const Dati& piste,int gp,Sequenza& s){
  if(gp<1||gp>17||exe.size()!=2128586||piste.size()<17*156496)
   throw std::invalid_argument("Edizione o GP");
  auto leggi32=[](const Dati& b,int off){
   unsigned v=0;
   for(int k=3;k>=0;k--)v=v*256+(unsigned char)b.at(off+k);
   if(v>100)throw std::invalid_argument("Tabella clima");
   return int(v);
  };
  Meteo m;
  m.zona=leggi32(piste,156496*(gp-1)+156476);
  m.stato=iniziale(m.zona,1+casuale(s,100));
  int off=0x1ee600+0xfc20+36*(m.zona-1)+12*(m.stato-1);
  int delta=casuale(s,6);
  float c=leggi32(exe,off)+delta,medio=leggi32(exe,off+4)+delta,fine=leggi32(exe,off+8)+delta;
  float a=((fine-c)*4.5f-(medio-c)*8.f)/126.f;
  float b=float((medio-c)/4.5f-4.5*a);
  int dir=2+casuale(s,7);
  int h=s.estrai(20,70),end=s.estrai(20,70),base=s.estrai(10,30);
  m.genera(s,a,b,c,8.f/111,h,float((end-h)/111.),base,dir);
  return m;
 }
 int stato=2;
 bool migliora=false,peggiora=false;
 std::array<int,112> valori{},pioggia{};
 struct LetturaClima {
  int aria,pista,umidita,intensita;
  int fascia()const{return intensita>25?3:intensita>15?2:intensita>0?1:0;}
 };
 std::array<int,112> aria{},pista{};
 static int indice(int orologio){
  if(orologio<0x317040)throw std::invalid_argument("Orologio");
  return std::min(111,(orologio-0x317040)/0x655a);
 }
 LetturaClima leggi(int i)const{
  return {aria.at(i)*64/100,pista.at(i)*64/100,valori.at(i)*2,pioggia.at(i)};
 }
 void tendenza(){
  migliora=valori[0]>30;peggiora=!migliora;
 }
 // Coefficienti del polinomio e della retta forniti dal chiamante.
 void genera(Sequenza& s,float a,float b,float c,float passo,float h,float p,int base,int dir=1){
  for(int i=0;i<=111;i++){
   long double x=(long double)passo*i;
   float t=float(a*x*x+b*x+c);
   float u=float((long double)p*i+h);
   u+=casuale(s,4)-2;
   pioggia[i]=0;
   if(stato==3){u=float(u*1.428571);pioggia[i]=base+casuale(s,9);}
   valori[i]=int(u*.5);
   aria[i]=int(std::floor(float(t*1.5625)+.5))+casuale(s,2);
   pista[i]=aria[i]+s.estrai(2,4);
   int tiro=casuale(s,100);
   if(tiro%2==0){dir+=tiro>49?1:-1;if(dir>8)dir=1;if(dir==0)dir=8;}
   direzione[i]=dir;
  }
  vento=s.estrai(5,52);tendenza();
 }
 static int iniziale(int zona,int tiro){
  if(zona<1||zona>3||tiro<1||tiro>101)throw std::invalid_argument("Clima");
  constexpr int limiti[]={0,25,30,45};
  return tiro<5+5*zona?3:tiro<limiti[zona]?2:1;
 }
 int aggiorna(int i,Sequenza& rng){
  if(i<0||i>111||stato<1||stato>3)throw std::invalid_argument("Campione");
  int primo=std::max(0,i-1);
  if(migliora&&valori[i]<33){
   migliora=false;
   if(stato>1&&--stato==2)
    for(int j=primo;j<=110;j++){pioggia[j]=0;valori[j]=valori[j]*7/10;}
  }
  if(peggiora&&valori[i]>26){
   peggiora=false;
   if(stato<3&&++stato==3){
    int base=rng.estrai(10,30);
    for(int j=primo;j<=110;j++){pioggia[j]=base+casuale(rng,10);valori[j]=valori[j]*10/7;}
   }
  }
  return stato;
 }
};
}
