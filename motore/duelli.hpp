#pragma once
#include "strategia.hpp"
namespace officina {
struct Traffico {
 int id=0,davanti=1,dietro=2,statoDavanti=1,statoDietro=1,bersaglioDavanti=-1;
 int escluso=0,modoDavanti=0,lato=1;
 float velocita=200,velDavanti=200,gap=9,gapDietro=50;
 bool zona=true,abilitato=true;
 bool consenso(Sequenza& s)const{
  auto occupato=[](int x){return x>=3&&x<=6;};
  if(!abilitato||velocita<velDavanti||(escluso&&escluso==davanti)||
     occupato(statoDavanti)||occupato(statoDietro)||gap>100||!zona)return false;
  if(modoDavanti==4)return s.estrai(0,1000)<=10;
  if(modoDavanti==1)return s.estrai(0,1000)<=5;
  return true;
 }
};
struct Duello {
 int fase=1,rivale=-1;
 float inizio=0,offset=0;
 void ingresso(float pos){if(fase==1){inizio=pos;fase=2;}}
 // Restituisce il numero di chiamate a 27B76, anche se il filmato viene filtrato.
 int passo(Traffico& t,float pos,float fine,float lunghezza,Sequenza& s){
  if(lunghezza<=0)throw std::invalid_argument("Circuito");
  bool ok=t.consenso(s);
  float delta=float((double(t.velocita)-t.velDavanti)*.2777777);
  float minimo=7.5f+std::max(0.f,delta),gap=t.gap;
  float avanzamento=pos-inizio;
  if(avanzamento<0)avanzamento+=lunghezza;
  float u=std::min(1.f,avanzamento/70.f);
  float y=float((3.L-2.L*u)*u*u);
  int richiami=0;
  auto affianca=[&]{fase=4;rivale=t.davanti;if(t.statoDavanti==1)gap=1000;};
  auto rientra=[&]{inizio=pos;fase=6;};
  switch(fase){
   case 1:offset=0;break;
   case 2:
    offset=0;
    if(finestraSorpasso(t.velocita,t.velDavanti,gap,fine-pos,ok)){
     fase=3;rivale=t.davanti;if(t.statoDavanti==1)gap=1000;
    }else fase=1;
    break;
   case 3:
    if(t.statoDavanti==1)gap=1000;
    offset=4*t.lato*y;if(y>=1)fase=4;
    break;
   case 4:
    if(rivale==t.dietro&&t.gapDietro>7.5f)++richiami;
    if(rivale!=t.davanti)++richiami;
    if(richiami||delta<0||!t.zona||gap>100)fase=5;
    if(t.statoDavanti==1)gap=1000;
    break;
   case 5:
    if(!t.zona)rientra();
    if(t.statoDavanti==1&&ok&&gap<20)affianca();
    if(t.gapDietro>8){if(ok)affianca();else rientra();}
    break;
   case 6:
    rivale=-1;offset=4*t.lato*(1-y);if(y>=1)fase=1;
    break;
   default:throw std::invalid_argument("Fase");
  }
  bool libero=fase==2||fase==4||(fase==1&&(t.statoDavanti==4||
    ((t.statoDavanti==5||t.statoDavanti==6)&&t.bersaglioDavanti==t.id&&t.velocita<t.velDavanti&&t.zona)));
  if(!libero&&gap<minimo){
   t.velocita-=float((minimo-gap)*3.62);
   if(t.velocita<0)t.velocita=1;
  }
  return richiami;
 }
};
struct Partecipante {
 float posizione=0,velocita=200;
 int campo6a4=0,campo6b4=1000,risultato=0,indiceGiro=0,voce4=0;
 int totale210=0,contatore224=0,contatore228=0;
 int flag6dc=0,contatore22c=0; bool fermo=false;
 void registra(int codice=3000){
  if(codice!=2000&&codice!=3000)throw std::invalid_argument("Codice");
  if(risultato)return;
  risultato=codice+indiceGiro+1;totale210+=voce4;
  if(codice==3000){++contatore224;++contatore228;flag6dc=1;}
  else{++contatore22c;flag6dc=2;}
 }
};
struct EventoPista {
 int punto=-1,tipo=0,scena=-1;
 bool doppio=false;
 bool applica(Partecipante& a,Partecipante* segue,int modo,bool occupato,bool blocco,Sequenza& s){
  if(punto<0||a.posizione<=punto||occupato||blocco)return false;
  punto=-1;
  doppio=false;
  int tiro=s.estrai(0,100);
  if(tiro>15&&s.estrai(0,100)>30){
   tipo=1;scena=15+s.estrai(0,1);a.campo6b4=a.campo6b4*80/100;return true;
  }
  a.registra();
  doppio=tiro<=15&&segue&&double(a.posizione)-segue->posizione<20&&segue->velocita>5&&!segue->campo6a4;
  if(doppio)segue->registra();
  tipo=doppio?3:2;scena=(doppio?0:2)+s.estrai(0,1);
  if(modo!=2){
   tipo=0;a.velocita=0;a.fermo=true;
   if(doppio){segue->velocita=0;segue->fermo=true;}
  }
  return true;
 }
};
}
