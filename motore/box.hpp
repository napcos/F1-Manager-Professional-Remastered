#pragma once
#include "assetto.hpp"
#include "strategia.hpp"
namespace officina {
struct SquadraBox {
 int livello=0,meccanici=0;
 static SquadraBox leggi(const Bytes& team,const Bytes& tecnici,int id){
  check(team.size()==19*1212&&tecnici.size()==76*148&&id>=1&&id<=12,"Dati personale");
  SquadraBox b;
  for(int j=0;j<76;j++)if(le(tecnici,j*148+60)==5&&int(le(tecnici,j*148+68))==id){
   b.livello=le(tecnici,j*148+112);break;
  }
  for(int j=0;j<5;j++)b.meccanici+=le(team,(id-1)*1212+1128+12*j);
  return b;
 }
 int ritardo()const{
  check(livello>=0&&livello<=5&&meccanici>=0,"Personale");
  return 100*(5-livello+max(0,16-meccanici));
 }
 int tempo(int litri,bool gomme,Sequenza& s)const{
  check(litri>=0&&litri<=10000,"Litri");
  int extra=ritardo();
  if(!litri)return extra+(gomme?s.estrai(850,1005):s.estrai(40,60));
  int q=litri/(gomme?8:9);
  if(gomme&&q<9)++q;
  return extra+150+100*q+s.estrai(0,100);
 }
};
struct BoxGestito {
 // La coda incide sul tempo fermo, non sul record del servizio.
 int compagno=0,guida=0,attesaTotale=0;
 SquadraBox squadra;
 int capacita=0,bagnato=1,ultimo=0,migliore=0,erogato=0;
 array<Treno,11> treni{};
 int servizio(Piano& p,Treno& g,int giro,bool piove,Sequenza& s){
  auto richiesta=p.coda.front();
  int numero=richiesta.treno<0?(piove?10:1):richiesta.treno;
  check(giro==richiesta.giro&&giro!=999&&numero>=0&&numero<=10&&p.treno>=1&&p.treno<=10,"Sosta");
  check(capacita>0&&capacita<=10000&&p.riserva>=0&&p.riserva<=capacita*10000&&richiesta.carico>=0&&richiesta.carico%10000==0,"Serbatoio o carico");
  int litri=richiesta.carico/10000;
  ultimo=squadra.tempo(litri,numero!=0,s);
  if(!migliore||ultimo<migliore)migliore=ultimo;
  erogato=min(capacita*10000-p.riserva,richiesta.carico);p.riserva+=erogato;
  if(numero){
   treni[p.treno]=g;
   if(numero==10&&bagnato>1){--bagnato;treni[10]={5,100,0,true};}
   g=treni[numero];p.treno=numero;
  }
  move(p.coda.begin()+1,p.coda.end(),p.coda.begin());p.coda.back()={1,0,0};++p.numero;
  return ultimo;
 }
 BoxGestito(SquadraBox staff,int litri,int wet=1):squadra(staff),capacita(litri),bagnato(wet){
  check(wet>=1,"Treni da pioggia");treni.fill({2,100,0,false});treni[10]={5,100,0,true};
 }
};
struct Manuale {
 enum Fase {attesa,ferma,sollevata,abbassata,partita};
 Fase fase=attesa;
 int operazione=0,riserva,limite,rifiuti=0;
 bool pompa=false;
 Manuale(int carico,int litri):riserva(carico),limite(0){
  check(litri>0&&litri<=10000&&carico>=0&&carico<=litri*10000,"Serbatoio");
  limite=litri*10000;
 }
 bool no(){++rifiuti;return false;}
 bool segnale(){
  if(fase==attesa){fase=ferma;return true;}
  if(fase!=abbassata||pompa)return no();
  fase=partita;return true;
 }
 bool cric(){
  if(fase==ferma){fase=sollevata;return true;}
  if(fase!=sollevata||(operazione!=0&&operazione!=4))return no();
  fase=abbassata;return true;
 }
 bool ruote(bool chiave){
  if(fase!=sollevata||operazione>=4||chiave!=(operazione==0||operazione==3))return no();
  ++operazione;return true;
 }
 bool tanica(){
  if(fase==attesa||fase==partita||(!pompa&&riserva==limite))return no();
  pompa=!pompa;return true;
 }
 void impulso(){
  if(pompa){riserva=min(limite,riserva+900);if(riserva==limite)pompa=false;}
 }
};
}
