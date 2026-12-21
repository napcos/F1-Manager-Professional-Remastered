#include "motore/ponte.hpp"
#include "motore/reparti.hpp"
#include <cassert>
#include <iostream>
void verificaBox(){
 using namespace officina;
 Griglia gr;
 for(int id:{8,2,3})gr.posti.push_back({{id},90000,1,0,true});
 std::map<int,Piano> piani;
 for(int id:{8,2,3})piani[id].coda[0]={1,0,400000,0};
 Gara gara(gr,5000,10,piani);
 gara.via();
 for(int id:{8,2,3})gara.avanza(id,40);
 SquadraBox staff{5,16},ridotta{3,13};
 Sequenza s{42},t{42};
 assert(ridotta.tempo(40,true,s)-staff.tempo(40,true,t)==500);
 BoxGestito prima(staff,150,1),seconda(staff,150,1),altra(staff,150,1);
 prima.compagno=2;seconda.compagno=8;altra.compagno=99;
 Treno gomme{2,100,0,false};
 gara.sostaGestita(8,prima,gomme,false,s);
 gara.servizio(8,125);
 gara.sostaGestita(2,seconda,gomme,false,s);
 gara.sostaGestita(3,altra,gomme,false,s);
 assert(!prima.attesaTotale&&!altra.attesaTotale);
 assert(seconda.attesaTotale==prima.ultimo-125);
 assert(gara.leggi(2).box==seconda.attesaTotale+seconda.ultimo);
 gara.servizio(2,seconda.attesaTotale);
 assert(gara.leggi(2).box==seconda.migliore);
}
int main(){
 verificaBox();
 using officina::effettoAssemblaggio;
 int vuoto[5]{},esperti[5]{0,0,0,0,5},misti[5]{1,0,0,0,4};
 assert(effettoAssemblaggio(vuoto,1)==35);
 assert(effettoAssemblaggio(esperti,1)==-5);
 assert(effettoAssemblaggio(misti,1)==-2);
 assert(effettoAssemblaggio(esperti,2)==2);
 std::cout<<"Assemblaggio e rischio guasti OK\n";
}
