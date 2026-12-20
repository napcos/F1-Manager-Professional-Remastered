#pragma once
#include "stagione.hpp"
#include <cmath>
namespace officina {
struct TabelleIA {
 std::array<std::string,71> nomi;
 std::array<std::string,59> cognomi;
 std::array<int,9> fornitori;
};
struct Debuttante {
 std::string nome;
 int ritratto,statura,peso,campo6c,a4,ac,c4;
 static Soldi salario(const Contratto& p){
  return 4000*p.merito()+500000*(p.a8>80)+2000000*(p.a8>95)+2000000*(p.a8==100);
 }
 void genera(const TabelleIA& t,Contratto& p,Corridore& c,Sequenza& s){
  int i=s.estrai(0,70),j=s.estrai(0,58);
  nome=t.nomi[i]+" "+t.cognomi[j];ritratto=j+56;
  p={};c={};p.libero=true;
  statura=s.estrai(160,190);campo6c=s.estrai(1,15);p.eta=s.estrai(18,24);
  peso=statura-120+s.estrai(0,30);a4=s.estrai(50,100);p.a8=s.estrai(70,100);
  ac=s.estrai(1,5);c.campoB0=p.b0=s.estrai(1,20);p.b8=s.estrai(70,100);
  p.bc=s.estrai(60,100);c.campoC0=s.estrai(70,100);c4=s.estrai(70,100);
  p.compleanno=s.estrai(1,12);s.estrai(50,500);
  p.stipendio=salario(p);
 }
};
inline int voto(int posto,Sequenza& s,bool ritirato=false,bool flag70c=false){
 if(!posto)return 1;
 if(flag70c)return 2;
 if(ritirato)return s.estrai(1,2);
 return posto<=3?12-posto:posto<=6?7:posto<=10?5:posto<=17?4:3;
}
struct EvoluzioneIA {
 int id,motore,livello;
 bool gestita;
 float reale;
 int riserva,massa;
 float a,b,c;
 void dopoGP(int x,int y){
  float d=(x+y)*.5f-reale;
  if(d)reale=std::max(1.f,float(reale+std::copysign((std::abs(d)+1)*reale*.0125,d)));
  livello=std::clamp(int(reale+.5f),1,9);
 }
 void anno(const TabelleIA& t,Sequenza& s){
  if(gestita||id==3||s.estrai(1,100)>=20)return;
  motore=t.fornitori[livello>=5?s.estrai(0,2):livello>=3?s.estrai(3,6):s.estrai(7,8)];
 }
 void mese(const std::array<int,7>& valori,Sequenza& s){
  if(gestita)return;
  constexpr int pesi[]={20,5,100,30,30,5,10};
  int somma=0;
  for(int i=0;i<7;i++)somma+=valori[i]*pesi[i];
  int budget=18+livello;
  if(budget>riserva){
   int n=s.estrai(1,2);riserva+=18*n;
   auto interpola=[n](long double x,int y){return float(((9-n)*x+n*y)*(1.f/9));};
   a=interpola(a,int(a));b=interpola(b,int(b*1.2));c=interpola(c,int(c));return;
  }
  riserva-=budget/3;
  auto delta=[](int n){return float(n*.00625)*(1.f/3);};
  for(int k=0;budget>=3;k++){
   if(k>=512)throw std::runtime_error("Sviluppo senza progresso");
   int n=s.estrai(0,2);
   if(4*n<=budget){
    while(n&&int(massa*(1.f-delta(n)))<505000)--n;
    massa=int(massa*(1.f-delta(n)));budget-=4*n;
   }
   n=s.estrai(1,2);
   if(3*n<=budget){a=std::min(somma/200.f,a*(1.f+delta(n)));budget-=3*n;}
   n=s.estrai(0,2);
   if(3*n<=budget){c*=1.f+delta(n);budget-=3*n;}
   n=s.estrai(1,2);
   if(5*n<=budget){b*=1.f-delta(n);budget-=5*n;}
   float tmp=b-(livello+6)*(1.f/12)*.625f*(1.f/3);
   if(tmp>=a*.5f)b=tmp;
  }
 }
};
struct ScadenzaSponsor {
 int stato,giorni;
 bool avvisato=false;
 int giorno(){
  if(stato!=1&&stato!=4)return 0;
  --giorni;
  int codice=!avvisato&&giorni<30?(stato==1?5:10):0;
  if(codice)avvisato=true;
  if(giorni<0)*this={};
  return codice;
 }
};
}
