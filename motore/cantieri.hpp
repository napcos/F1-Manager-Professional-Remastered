#pragma once
#include "disegno.hpp"
namespace officina {
struct Stabilimento: Cantieri {
 int squadra,ora;
 explicit Stabilimento(const Bytes& dati,int id,int h):squadra(id),ora(h){
  check(id>=1&&id<=12&&h>=0&&h<24&&dati.size()==19*1212,"Dati stabilimento");
  for(int j=1;j<=24;j++){
   int p=(id-1)*1212+348+20*j;
   int tipo=le(dati,p+4),res=le(dati,p);
   check(tipo>=0&&tipo<=5&&res==0,"Richiesto organico iniziale senza lavori pendenti");
   lotti[j-1]={tipo,0,0};
  }
 }
 int attivi(int tipo)const{
  check(tipo>=1&&tipo<=5,"Tipo");
  int n=0;for(auto l:lotti)n+=l.tipo==tipo&&!l.residuo;return n;
 }
 void aggiorna(FabbricaIA& f)const{
  check(f.id==squadra,"Squadra diversa");f.staff[0]=attivi(2);
 }
 // Il codice evento 17 porta come parametro (tipo-1)*1000+lotto.
 std::vector<int> avanza(int ore){
  check(ore>=0,"Tempo negativo");std::vector<int> fine;
  while(ore>0){
   int passo=std::min(ore,24-ora);
   for(auto l:lotti)if(l.ore>0)passo=std::min(passo,l.ore);
   ora=(ora+passo)%24;ore-=passo;
   for(int j=0;j<24;j++){
    auto& l=lotti[j];
    if(!ora&&l.residuo>0)--l.residuo;
    if(l.ore>0){
     l.ore-=passo;
     if(!l.ore){l.residuo=0;fine.push_back((l.tipo-1)*1000+j+1);}
    }
   }
  }
  return fine;
 }
};
}
