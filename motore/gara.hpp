#pragma once
#include "qualifiche.hpp"
#include "box.hpp"
#include <cmath>
namespace officina {
struct AutoGara {
 RigaGP riga;
 Piano piano;
 Partecipante evento;
 double distanza=0;
 int giro=0,box=0,arrivo=0,bonus=0;
 bool attiva()const{return !riga.fermo&&!arrivo;}
 bool avviso()const{return attiva()&&piano.coda[0].avviso==giro;}
 float laterale(int bordoA,int bordoB,int indice)const{
  return (bordoB-bordoA)*.5f+(indice%2?-2.f:2.f);
 }
};
class Gara {
 int lunghezza,giri,arrivati=0;
 bool partita=false;
 std::vector<int> ordine;
 std::map<int,AutoGara> autoGP;
 std::set<int> attesi;
 AutoGara& attiva(int id){
  auto& a=autoGP.at(id);
  if(!partita||!a.attiva()||finita())throw std::logic_error("Vettura non in corsa");
  return a;
 }
public:
 bool richiamo(int id,int ruolo,int prima,int dopo){
  auto& a=attiva(id);
  return !a.box&&a.piano.meteo(ruolo,a.giro,0,prima,dopo);
 }
 Gara(const Griglia& g,int metri,int tornate,const std::map<int,Piano>& piani):
 lunghezza(metri),giri(tornate){
  if(metri<=257||metri>30000||tornate<1||tornate>200)throw std::invalid_argument("Circuito");
  for(auto r:g.partenti()){
   AutoGara a{};a.riga=r;a.piano=piani.at(r.id);
   a.distanza=float(metri-4-11*int(ordine.size()));
   if(!autoGP.emplace(r.id,a).second)throw std::invalid_argument("Duplicato");
   ordine.push_back(r.id);
  }
  if(ordine.empty())throw std::invalid_argument("Nessun partente");
 }
 void via(){
  if(partita)throw std::logic_error("Via gia dato");
  partita=true;
 }
 bool finita()const{
  if(arrivati)return attesi.empty();
  return std::all_of(autoGP.begin(),autoGP.end(),[](auto& x){return x.second.riga.fermo;});
 }
 void aggiornaRiserva(int id,int valore){auto& p=attiva(id).piano;p.riserva=valore;p.emergenzaIA();}
 const AutoGara& leggi(int id)const{return autoGP.at(id);}
 void avanza(int id,float metri){
  auto& a=attiva(id);
  if(a.box||!std::isfinite(metri)||metri<0||metri>lunghezza)throw std::invalid_argument("Avanzamento");
  a.distanza+=metri;
  if(a.distanza<(a.giro+1)*lunghezza)return;
  ++a.giro;
  if(a.giro<=giri)return;
  a.arrivo=++arrivati;a.bonus=3000-100*(arrivati-1);
  if(arrivati==1){
   for(auto& [n,v]:autoGP)if(v.attiva()&&v.giro==giri)attesi.insert(n);
  }else attesi.erase(id);
 }
 void incidente(int id,int altro=0){
  attiva(id);
  if(altro){if(altro==id)throw std::invalid_argument("Stessa vettura");attiva(altro);}
  for(int n:{id,altro})if(n){
   auto& a=autoGP.at(n);a.evento.indiceGiro=std::max(0,a.giro-1);
   a.evento.registra(3000);a.riga.fermo=true;a.box=0;attesi.erase(n);
  }
 }
 void ritira(int id,int codice=3000){
  auto& a=attiva(id);a.evento.indiceGiro=std::max(0,a.giro-1);
  a.evento.registra(codice);a.riga.fermo=true;a.box=0;attesi.erase(id);
 }
 void fermaManuale(int id){auto& a=attiva(id);if(a.box)throw std::logic_error("Gia fermo");a.box=1;}
 void fineManuale(int id,int riserva,int treno){
  auto& a=attiva(id);auto& p=a.piano;
  if(!a.box)throw std::logic_error("Nessuna sosta");
  a.box=0;p.riserva=riserva;p.treno=treno;++p.numero;
  std::move(p.coda.begin()+1,p.coda.end(),p.coda.begin());p.coda.back()={1,0,0};
 }
 void sostaGestita(int id,BoxGestito& box,Treno& g,bool piove,Sequenza& s){
  auto& a=attiva(id);if(a.box||a.giro<1)throw std::logic_error("Ingresso box");
  // Il compagno potrebbe non aver superato il 107% o essersi ritirato.
  auto altro=autoGP.find(box.compagno);
  int coda=altro!=autoGP.end()&&altro->second.attiva()?altro->second.box:0;
  a.box=coda+box.servizio(a.piano,g,a.giro,piove,s);
  box.attesaTotale+=coda;
 }
 int entra(int id,int meteo,Sequenza& s){
  auto& a=attiva(id);
  if(a.box||a.giro<1)throw std::logic_error("Ingresso box");
  return a.box=a.piano.esegui(a.giro,meteo,s);
 }
 void servizio(int id,int dt){
  auto& a=attiva(id);
  if(!a.box||dt<0)throw std::invalid_argument("Servizio");
  a.box=std::max(0,a.box-dt);
 }
 std::vector<RigaGP> classifica()const{
  auto ids=ordine;
  std::stable_sort(ids.begin(),ids.end(),[&](int i,int j){
   auto& a=leggi(i);auto& b=leggi(j);
   if(a.arrivo&&b.arrivo)return a.arrivo<b.arrivo;
   if(a.arrivo||b.arrivo)return a.arrivo!=0;
   return a.distanza>b.distanza;
  });
  std::vector<RigaGP> v;
  for(auto id:ids)v.push_back(leggi(id).riga);
  return v;
 }
};
}
