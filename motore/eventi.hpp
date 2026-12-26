#pragma once
#include "duelli.hpp"
namespace officina {
// Ramo B1F8F, campo +708 diverso da zero, vettura in movimento.
inline int rischioFreni(int posizione){
 return -int(float(40.-posizione*0.851063829787234));
}
struct RischioVettura {
 int campo710Indicizzato=0,riferimento730=30,codice5d4=0;
 bool usa14=false,sessione6=true;
 int soglia(int indice30,int mediaAli,int campo14,bool pioggia,bool treno10)const{
  if(indice30<0||indice30>100||mediaAli<0||mediaAli>90)
   throw std::invalid_argument("Valori assetto");
  int v=(100-indice30)/2+campo710Indicizzato/2+campo710Indicizzato/3;
  v+=6*std::clamp(riferimento730-mediaAli,-5,5);
  if(pioggia)v+=13+(treno10?0:30);
  if(usa14)v+=rischioFreni(campo14);
  if(sessione6){
   v+=codice5d4==1?10:codice5d4==2?-40:codice5d4==4?20:0;
   v=std::max(0,v);
  }
  return v;
 }
};
struct Guasto {
 int giro=-1,punto=-1;
 static Guasto estrai(int soglia,int giri,int metri,Sequenza& s){
  if(giri<6||metri<2000)throw std::invalid_argument("Circuito");
  if(s.estrai(1,100)>soglia)return {};
  return {s.estrai(3,giri-3),s.estrai(1000,metri-1000)};
 }
 static Guasto ia(int gp,int livello,int giri,int metri,Sequenza& s){
  return estrai(std::max(0,15-gp-livello+s.estrai(5,8)),giri,metri,s);
 }
};
struct RischioTecnico {
 struct Componente {int condizione,qualita;};
 std::array<Componente,15> parti{};
 int gp=1,concentrazione=100,servizio=3,livello=1;
 float correttore=0;
 int margine=0;
 std::array<int,5> rapporti{1,12,23,34,45};
 int soglia()const{
  int punti=0;float somma=0;
  for(auto p:parti){
   int v=p.condizione;
   if(v<0)return 100;
   punti+=v==0?100:v<=10?60:v<=20?30:v<=30?15:v<=50?8:v<=70?2:0;
   somma+=p.qualita;
  }
  punti+=10-gp+10-concentrazione/10;
  punti+=int(15.-float(somma*(1.f/15))*4.)+10-3*servizio+int(correttore)-5*(livello-1);
  punti-=std::min(0,margine);
  int minimo=9999;
  for(int i=1;i<5;i++)minimo=std::min(minimo,rapporti[i]-rapporti[i-1]);
  return std::clamp(punti+(minimo<=6?40:minimo<=8?8:0),0,100);
 }
};
struct RischioIA {
 float parametro=80;
 int scarto=0;
 Guasto guasto{};
 EventoPista errore{};
 int lievi=0,ritiro=0;
 bool penalita=false;
 void nuovoGiro(int metri,bool pioggia,Sequenza& s,int freni=47){
  penalita=false;
  errore.punto=puntoEvento(max(0,sogliaIA(0,parametro,scarto,pioggia,s)+rischioFreni(freni)),metri,s);
 }
};
}
