#pragma once
#include "contratti.hpp"
namespace officina {
struct TariffeSponsor {
 std::array<int,56> tipi{};
 std::array<int,25> prezzi{};
 std::array<int,5> pesi{};
 std::array<int,20> basi{};
 int base(int classe,int indice)const{
  if(classe<1||classe>5||indice<1||indice>4)throw std::invalid_argument("Classe");
  return basi.at(4*(classe-1)+indice-1);
 }
 struct Valore {int numero=0,peso=0,importo=0;};
 Valore valuta(const RegistroSponsor& r,int livello,int gruppo=2)const{
  Valore v;
  int fascia=std::clamp(livello-2,1,5)-1;
  for(size_t i=0;i<56;++i)if(r.spazi[i].second==gruppo){
   int k=tipi[i]-1;
   v.peso+=pesi.at(k);v.importo+=prezzi.at(5*fascia+k);++v.numero;
  }
  return v;
 }
};
struct Offerta {
 int grado,anni,importo;
 bool firmabile()const{return grado>=1&&grado<=3;}
 static Offerta valuta(int valore,int base,int indice,int anni){
  if(indice<1||indice>4||anni<1||anni>5||base<0||valore<0)
   throw std::invalid_argument("Parametri offerta");
  constexpr double moltiplicatori[]={.7,.9,1.05,1.15};
  int soglia=int((long double)base*moltiplicatori[indice-1]);
  long double s=soglia;
  int grado=valore>s*1.2?1:valore>s?2:valore>s*.9?3:valore>s*.8?4:5;
  return {std::min(5,grado+(anni==5?100:std::max(0,anni-2))),anni,base};
 }
 bool firma(Pratica& p,DataSponsor oggi,bool rinvia,Soldi& cassa,Soldi& costiFirma,int gp=1,int modifica=0)const{
  if(!firmabile()||anni<1||anni>4||p.inAttesa||(p.stato!=0&&p.stato!=2))return false;
  int n=oggi.durata(oggi.anno);
  if(oggi.ordinale<1||oggi.ordinale>n)throw std::invalid_argument("Data");
  int giorni=n-oggi.ordinale;
  int extra=rinvia||oggi.ordinale>n-61;
  for(int i=1;i<anni+extra;i++)giorni+=oggi.durata(oggi.anno+i);
  if(gp<1||gp>18||Soldi(importo)+modifica<0)throw std::invalid_argument("Pagamento");
  Soldi annuo=Soldi(importo)+modifica;
  Soldi incasso=gp==1?annuo:Soldi((long double)annuo*(1./17)*(18-gp));
  cassa+=incasso;
  cassa-=6000;costiFirma+=6000;
  p.stato=1;p.attiva=false;p.avviso=0;p.giorni=p.quota=giorni;
  return true;
 }
};
inline int esito(Pratica& p,int classe,int livello,int indice,int tiro){
 if(!p.inAttesa||classe<1||classe>5||indice<1||indice>5||tiro<1||tiro>1000)
  throw std::invalid_argument("Esito");
 int d=classe-livello;
 float soglia=float((long double)p.quota/(d<=1?100:d==2?150:200)*(d<=1?35:d==2?25:15));
 p.attiva=p.inAttesa=false;p.quota=p.giorni=0;
 return std::max(1,indice-(soglia*10.L>tiro));
}
struct ParametriMotore {
 int campo470,campo474;
 void inizializza(int squadra,Sequenza& s){
  if(squadra==3)return;
  campo470+=4-s.estrai(0,8);campo474+=4-s.estrai(0,8);
 }
};
}
