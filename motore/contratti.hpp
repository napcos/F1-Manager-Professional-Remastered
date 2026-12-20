#pragma once
#include "evoluzione.hpp"
namespace officina {
struct DataSponsor {
 int anno,ordinale; // 1 = primo gennaio
 static int durata(int a){return 365+(a%4==0&&(a%100!=0||a%400==0));}
 int allinea(int giorni)const{
  if(ordinale<1||ordinale>durata(anno)||giorni<0)throw std::invalid_argument("Data sponsor");
  int a=anno,n=0;
  while(durata(a)<=giorni-n+static_cast<long long>(ordinale)-1){
   long long prossimo=static_cast<long long>(n)+durata(a);
   if(prossimo>2147483647)throw std::overflow_error("Durata");
   n=int(prossimo);++a;
  }
  return std::max(0,n-ordinale+1);
 }
};
struct RegistroSponsor {
 std::array<std::pair<int,int>,56> spazi{};
 std::map<int,int> categorie;
 Soldi spese=0;
};
struct Pratica {
 int id,stato,giorni,categoria;
 int quota=0,totale=0,avviso=0;
 bool attiva=false,inAttesa=false;
 Soldi spese=0;
 struct Evento {int messaggio=0;bool scaduto=false,principale=false,decisione=false;};
 Evento aggiorna(DataSponsor oggi,RegistroSponsor& r,Soldi& cassa){
  Evento e;
  if(inAttesa)return e;
  if(stato==0||stato==2){
   if(!attiva&&quota<=0)return e;
   giorni=oggi.allinea(giorni)-1;
   if(!attiva){attiva=true;totale+=quota;}
   cassa-=1500;r.spese+=1500;spese+=1500;
   if(giorni<0)e.decisione=inAttesa=true;
   return e;
  }
  if(stato!=1&&stato!=4)return e;
  giorni=oggi.allinea(giorni)-1;
  int codice=stato==1?5:10;
  if(giorni<30&&avviso!=codice)e.messaggio=avviso=codice;
  if(giorni>=0)return e;
  e.scaduto=true;
  for(auto& x:r.spazi)if(x.first==id)x={};
  if(stato==4){
   r.categorie[categoria]=0;e.principale=categoria==1;categoria=0;
  }
  stato=giorni=quota=avviso=0;attiva=false;
  return e;
 }
};
struct DatiMotore {
 std::array<int,4> campi;
 auto visualizzati()const{
  auto x=campi;
  if(!x[0]){x[0]=605;x[1]=530;x[2]=480;}
  return x;
 }
};
}
