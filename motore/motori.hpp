#pragma once
#include "pista.hpp"
#include "offerte.hpp"
namespace officina {
struct Fornitura {
 int id,profilo,valore,massa;
 ParametriMotore riferimento,regolazione;
 int posizione=0;
 static int fornitore(int sponsor){
  constexpr int tab[]={0,21,23,0,29,42,32,0,52,57,77};
  for(int i=1;i<=10;i++)if(sponsor>0&&tab[i]==sponsor)return i;
  throw invalid_argument("Fornitore senza associazione verificata");
 }
 static Fornitura carica(const Bytes& b,int id,int profilo){
  check(b.size()==33240&&id>=1&&id<=10&&profilo>=0&&profilo<=3,"Fornitura");
  auto leggi=[&](int k){return int(le(b,3324*(id-1)+k));};
  ParametriMotore z{leggi(3320),leggi(3316)};
  return {id,profilo,leggi(52),leggi(68),z,z};
 }
 static Fornitura contratto(const Bytes& b,int sponsor,int tecnologia,Sequenza& s){
  if(tecnologia<1||tecnologia>4)throw invalid_argument("Tecnologia");
  auto f=carica(b,fornitore(sponsor),4-tecnologia);
  // Il ramo di firma a c3a75 effettua entrambe le estrazioni.
  f.regolazione.campo470+=4-s.estrai(0,8);
  f.regolazione.campo474+=4-s.estrai(0,8);
  return f;
 }
 Motore curva(const Bytes& b)const{return Motore(b,id-1,profilo);}
 void consegna(Scorte& scorte,int numero)const{
  scorte.registra(numero,{9,id,100,valore,Luogo::sede,0,19});
 }
 void correggi(Partecipante& p,int base,bool flag708)const{
  int d=abs(regolazione.campo470-riferimento.campo470);
  check(base>=0&&d<=100,"Regolazione prestazione");
  p.campo6b4=flag708?int(double((100-d)*0.01L*base)):base;
 }
 int durata(float iniziale)const{
  check(posizione>=0&&posizione<=132&&iniziale>0&&iniziale<2147483648.f,"Durata");
  int d=abs(regolazione.campo474-riferimento.campo474);
  int perdita=d?min(100,d):min(posizione,132-posizione);
  return int(float((100-perdita)*static_cast<long double>(iniziale)*0.01));
 }
 bool ciclo(Stato& stato,int distanza,float limiteCorretto)const{
  check(distanza>0&&stato.residuo>=0&&stato.residuo<=100,"Usura");
  int n=durata(limiteCorretto);
  float consumo=n?float(100.L*distanza/n):100.f;
  stato.residuo=max(0.f,stato.residuo-consumo);
  return stato.indicatore()==0;
 }
};
}
