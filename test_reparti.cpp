#include "motore/ponte.hpp"
#include "motore/reparti.hpp"
#include <cassert>
#include <iostream>
int main(){
 using officina::effettoAssemblaggio;
 int vuoto[5]{},esperti[5]{0,0,0,0,5},misti[5]{1,0,0,0,4};
 assert(effettoAssemblaggio(vuoto,1)==35);
 assert(effettoAssemblaggio(esperti,1)==-5);
 assert(effettoAssemblaggio(misti,1)==-2);
 assert(effettoAssemblaggio(esperti,2)==2);
 std::cout<<"Assemblaggio e rischio guasti OK\n";
}
