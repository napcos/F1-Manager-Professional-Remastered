#pragma once
#include "campionato.hpp"
namespace officina {
struct Cronometro {
 std::array<int,3> migliori{};
 int ultimo=0,giri=0;
 void registra(int punto,int tempo){
  if(punto<0||punto>2||tempo<=0)throw std::invalid_argument("Rilevamento");
  auto& v=migliori[punto];
  if(!v||tempo<v)v=tempo;
  if(punto==2){ultimo=tempo;++giri;}
 }
};
struct Posto {
 RigaGP riga;
 int tempo,fila,lato;
 bool entro107;
};
struct Griglia {
 std::vector<Posto> posti;
 int ripristinati=0;
 float limite=0;
 std::vector<RigaGP> qualifica()const{
  std::vector<RigaGP> v;
  for(auto& p:posti)v.push_back(p.riga);
  return v;
 }
 std::vector<RigaGP> partenti()const{
  std::vector<RigaGP> v;
  for(auto& p:posti)if(p.riga.flag6e0&&!p.riga.flag70c&&!p.riga.fermo)v.push_back(p.riga);
  return v;
 }
};
class Weekend {
 std::vector<RigaGP> elenco;
 std::set<int> gestiti;
 std::map<int,Cronometro> libere,qualifiche;
 bool inQualifica=false;
public:
 Weekend(std::vector<RigaGP> v,std::set<int> giocatori):elenco(v),gestiti(giocatori){
  if(v.empty()||v.size()>24)throw std::invalid_argument("Numero vetture");
  for(auto r:v){
   if(r.id<=0||!libere.emplace(r.id,Cronometro{}).second)throw std::invalid_argument("Pilota");
   qualifiche[r.id]={};
  }
  for(int id:gestiti)libere.at(id);
 }
 void passaAlleQualifiche(){inQualifica=true;}
 void registra(int id,int punto,int tempo){
  (inQualifica?qualifiche:libere).at(id).registra(punto,tempo);
 }
 const Cronometro& tempi(int id,bool q)const{return (q?qualifiche:libere).at(id);}
 Griglia ordine(int punto=2)const{
  if(punto<0||punto>2)throw std::invalid_argument("Punto");
  bool finale=inQualifica&&punto==2;
  Griglia g;
  for(auto r:elenco){
   int t=tempi(r.id,inQualifica).migliori[punto];
   if(finale&&r.flag70c&&gestiti.count(r.id)){
    if(t>std::numeric_limits<int>::max()/3)throw std::overflow_error("Tempo");
    t*=3;
   }
   g.posti.push_back({r,t,0,0,false});
  }
  std::stable_sort(g.posti.begin(),g.posti.end(),[](auto& a,auto& b){
   if(bool(a.tempo)!=bool(b.tempo))return a.tempo!=0;
   return a.tempo<b.tempo;
  });
  if(finale)g.limite=float(g.posti.front().tempo*1.07);
  for(size_t i=0;i<g.posti.size();i++){
   auto& p=g.posti[i];
   if(!finale)continue;
   p.fila=int(i/2)+1;p.lato=int(i%2);
   p.entro107=p.tempo>0&&p.tempo<g.limite;
   if(i<15&&!p.entro107)++g.ripristinati;
   p.riga.flag6e0=p.entro107||i<15;
  }
  return g;
 }
};
}
