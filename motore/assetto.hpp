#pragma once
#include "pista.hpp"
namespace officina {
// F1.EXE b25e9..b2702, coefficienti in DS 494c..4994.
// Durata utile in metri, prima delle correzioni del banco motore.
inline int durataMiscela(int metri,int m){
 if(metri<=0||metri>2147483397||m<0||m>64)return -1;
 double k=m<=6 ? m*.0083 :
          m<=20 ? .05+(m-7)*.0346 :
          m<=33 ? .5+(m-21)*.04166 :
          m<=46 ? 1.-(m-34)*.04166 :
          m<=60 ? .5-(m-47)*.0346 :
                  .05-(m-61)*.0125;
 return int(float(float(metri)*k));
}
inline array<int,4> rapporti(array<int,5> valori,int riduzione=0){
 array<int,4> n{};
 for(int x:valori){
  check(x>=0,"Regolazione negativa");
  if(x<=65)++n[x<=16?0:x<=33?1:x<=50?2:3];
 }
 constexpr int tab[4][6]={{900,1000,1100,1150,1150,1150},
 {900,950,1000,1100,1150,1150},{950,1000,1050,1100,1150,1150},
 {950,1000,1050,1100,1150,1150}};
 for(int i=0;i<4;i++)n[i]=tab[i][n[i]]-riduzione;
 return n;
}
// F1.EXE b1639..b16f1, dopo la distribuzione dei rapporti.
inline void miscela(array<int,4>& fasce,int valore){
 check(valore>=0&&valore<=64,"Miscela");
 const int fattori[]={900+3*valore,950+2*valore,1050-2*valore,1100-3*valore};
 for(int i=0;i<4;i++)fasce[i]=fasce[i]*fattori[i]/1000;
}
struct Treno {int tipo,condizione,metri=0;bool pioggia=false;};
struct Esito {int fascia,durata,perdita,correttivo;bool inadatto;};
class Pneumatici {
 array<int,6> valori{};
public:
 explicit Pneumatici(const Bytes& b){
  check(b.size()==2128586,"Edizione inattesa");
  for(int i=1;i<=5;i++)valori[i]=le(b,0x1ee600+0xc340+4*i);
  check(valori==array<int,6>{0,300000,200000,100000,70000,200000},"Tabella gomme");
 }
 Esito giro(Treno& g,int metriUsura,int metriPercorsi,bool piove,int datoMeteo,
           int regolazione=18,bool applicaMeteo=true,bool applicaTipo=true)const{
  check(g.tipo>=1&&g.tipo<=5&&g.condizione>=0&&g.condizione<=100&&metriUsura>0&&metriPercorsi>0&&regolazione>=0&&regolazione<=18&&datoMeteo>=0&&datoMeteo<=100,"Dati giro");
  int f=g.condizione>=95?0:g.condizione>=70?1:g.condizione>=33?2:3;
  float durata=g.pioggia&&!piove?80000:valori[g.tipo];
  durata=float(durata*(1-(18-regolazione)*.01));
  float term=float(datoMeteo*.64);
  term=float((term-22.)*.01);term=float(term*1.5);
  if(!piove&&term>0)durata=float(durata*(1.L-term));
  int perdita=max(1,int(float(100.L*metriUsura/int(durata))));
  static constexpr int matrice[2][5][4]={
   {{-19,-17,-20,-25},{-4,0,-8,-17},{4,17,8,0},{28,32,24,17},{0,0,0,0}},
   {{-8,-7,-10,-12},{-2,0,-4,-7},{2,8,4,0},{14,16,12,8},{0,0,0,0}}};
  int mod=applicaTipo?matrice[piove][g.tipo-1][f]:0;
  if(applicaMeteo)mod-=piove?(g.pioggia?500:650):(g.pioggia?200:0);
  g.metri+=metriPercorsi;g.condizione=max(0,g.condizione-perdita);
  return {f+1,int(durata),perdita,mod,applicaMeteo&&piove!=g.pioggia};
 }
};
}
namespace officina {
inline int coefficienteCurva(int base,const Esito& e,int regolazione=1){
 return std::max(1,base+e.correttivo-2*(regolazione-1));
}
}
