#pragma once
#include "regolamento.hpp"
#include <cstring>
namespace officina {
struct TecnicaIA {
 float carico,resistenza,rischio;
 int residuo;
 static TecnicaIA iniziale(const Bytes& b,int id,int indice,int lavoro){
  check(b.size()==2128586&&id>=1&&id<=12&&indice>=1&&indice<=10&&lavoro>=40&&lavoro<=70,"Profilo IA");
  auto leggi=[&](int p,int i){auto u=le(b,0x1ee600+p+4*i);float v;std::memcpy(&v,&u,4);return v;};
  return {leggi(0xf410,id),leggi(0xf460,id),leggi(0xf4b0,indice),lavoro};
 }
 void aggiorna(int k,long double c,long double r){
  if(!k)return;
  auto mix=[k](float v,long double coeff){
   return float(((9-k)*(long double)v+int(v*coeff)*k)*(1.f/9));
  };
  carico=mix(carico,c);resistenza=mix(resistenza,r);rischio=mix(rischio,1);
  residuo+=18*k;
 }
 // Solo il primo stadio del ciclo 3408b. Il chiamante gestisce gli altri aggiornamenti.
 int consuma(int livello,Sequenza& s){
  check(livello>=0&&livello<=100,"Livello IA");
  int quota=18+livello;
  if(quota>residuo){aggiorna(s.estrai(1,2),1,1.2);return 0;}
  residuo-=quota;return quota;
 }
};
struct ImpattoIA {int k;bool forte;};
struct ReazioneIA {
 std::map<int,TecnicaIA> dati;
 std::map<int,ImpattoIA> esiti;
 void applica(const Norme& a,const Norme& b,const std::vector<int>& ordine,Sequenza& s){
  esiti.clear();
  int n=0,cambi=0;bool fondo=false;
  for(auto [tipo,m]:a.limiti){
   auto p=b.limiti.at(tipo);
   if(tipo==6||p==m)continue;
   ++cambi;bool cresce=true;
   for(int i=0;i<3;i++){
    cresce&=p[i]>m[i];
    if(tipo==13&&p[i]<m[i])fondo=true;
   }
   if(!cresce)++n;
  }
  if(!cambi||dati.empty())return;
  check(std::set<int>(ordine.begin(),ordine.end()).size()==ordine.size(),"Ordine duplicato");
  for(auto& t:dati)check(std::find(ordine.begin(),ordine.end(),t.first)!=ordine.end(),"Team mancante");
  for(int id:ordine){
   int k=s.estrai(0,n);
   bool forte=fondo&&s.estrai(1,100)<(100/n)*k;
   if(!dati.count(id))continue;
   esiti[id]={k,forte};
   dati.at(id).aggiorna(k,forte?.7f:.8f,forte?1.5f:1.3f);
  }
 }
};
}
