#pragma once
#include "durata.hpp"
#include "disegno.hpp"
#include "esperienza.hpp"
#include "vettura.hpp"
namespace officina {
class Ciclo {
 Stagione& st;
 const Bytes &exe,&teams;
 int squadra;
 Soldi& saldo(){return st.mondiale.squadre.at(squadra).cassa;}
 int slot(int tipo)const{
  check(st.norme.value().attuali().limiti.count(tipo),"Tipo");
  return le(exe,0x1ee600+0xcc40+4*tipo);
 }
 struct Versione{int tipo,origine,pronta;};
 struct Ordine{int progetto,consegna,costo,massa,qualita,materiale;};
 map<int,Versione> versioni;
 map<int,Ordine> ordini;
 map<int,Progetto> dati;
 map<int,int> masse;
 int oggi=0;
 void valida(int id)const{
  check(st.norme->esiste(id)&&!st.norme->difetti(id),"Progetto fuori norma");
  check(versioni.at(id).pronta<=oggi,"Disegno in corso");
 }
public:
 RegistroProve prove;
 Ciclo(Stagione& s,const Bytes& b,const Bytes& t,int team):st(s),exe(b),teams(t),squadra(team){
  check(st.norme&&team>=1&&team<=12&&st.mondiale.squadre.count(team),"Stagione");
 }
 int giorno()const{return oggi;}
 int origine(int id)const{return versioni.at(id).origine;}
 int qualita(int pezzo)const{return ordini.at(pezzo).qualita;}
 int disegna(int id,int tipo,int padre,Misure misure,Progetto datiAuto,int tecnico,float reparto,int x,int y,bool singolo=false){
  int i=slot(tipo);
  check(id>0&&!versioni.count(id)&&!st.norme->esiste(id),"ID progetto");
  if(padre)check(versioni.at(padre).tipo==tipo&&versioni.at(padre).pronta<=oggi,"Origine");
  for(int j=0;j<3;j++)check(misure[j]>0&&misure[j]<=st.norme->attuali().limiti.at(tipo)[j],"Dimensioni");
  auto p=Disegno::preventivo(exe,i,tecnico,reparto,x,y,singolo);
  check(saldo()>=p.costo&&p.giorni<=INT32_MAX-oggi,"Disegno");
  st.norme->registra(id,tipo,misure);
  versioni[id]={tipo,padre,oggi+p.giorni};dati[id]=datiAuto;
  saldo()-=p.costo;return p.giorni;
 }
 int produci(int pezzo,int id,int grammi,int tecnico,int materiale,int risorse,int stelle,int fornitore){
  valida(id);
  check(pezzo>0&&grammi>0&&!ordini.count(pezzo)&&!st.magazzino.presente(pezzo),"Esemplare");
  FabbricaIA f(exe,teams,squadra,slot(versioni.at(id).tipo));
  int p[3];
  check(part_quote(f.limiti.data(),f.staff.data(),tecnico,materiale,risorse,stelle,fornitore,p),"Preventivo");
  check(p[0]>=0&&saldo()>=p[0]&&p[1]<=INT32_MAX-oggi,"Produzione");
  ordini[pezzo]={id,oggi+p[1],p[0],grammi,p[2],materiale};saldo()-=p[0];return p[1];
 }
 void avanza(int giorni){
  check(giorni>=0&&giorni<=INT32_MAX-oggi,"Giorni");
  int fine=oggi+giorni;
  for(auto [n,o]:ordini)if(o.consegna>oggi&&o.consegna<=fine)
   check(!st.magazzino.presente(n),"ID occupato");
  for(auto [n,o]:ordini)if(o.consegna>oggi&&o.consegna<=fine){
   int tipo=versioni.at(o.progetto).tipo;
   st.magazzino.registra(n,{tipo,o.progetto,100,o.costo,Luogo::sede,0,14,0,o.qualita,durataIniziale(tipo,o.qualita)});
   masse[n]=o.massa;
  }
  oggi=fine;
 }
 int monta(int pezzo,Luogo autoScelta){
  check(st.magazzino.presente(pezzo),"Pezzo non consegnato");
  valida(ordini.at(pezzo).progetto);
  return st.magazzino.monta(pezzo,autoScelta,Luogo::sede);
 }
 DatiAuto vettura(Luogo v)const{return daScorte(st.magazzino,v,masse,dati,{});}
};
}
