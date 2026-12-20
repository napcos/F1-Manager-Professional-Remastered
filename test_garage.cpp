#include "motore/garage.hpp"
#include <cassert>
#include <iostream>
int main(){
    officina::Garage g;
    int rows[27]{}, parts[]={0,0,-1,8};
    assert(g.carica(parts,4,rows));
    assert(g.cambia(rows,0,0,1));
    assert(!g.cambia(rows,1,0,1));
    assert(!g.cambia(rows,2,8,3));
    assert(!g.cambia(rows,0,0,4));
    assert(g.cambia(rows,0,0,2) && g.liberi[1]==0);
    assert(g.cambia(rows,2,0,1) && g.scorte[0]==0);
    assert(g.cambia(rows,2,0,0) && g.scorte[0]==1);
    rows[9]=2;
    assert(!g.carica(parts,4,rows));
    std::cout<<"Garage C++ OK\n";
}
