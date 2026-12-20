#include "motore/calendario1997.hpp"
#include <cassert>
#include <iostream>
int main(){
    using namespace carriera;
    int gp[17];
    for(int i=0;i<17;++i) gp[i]=62+i*14;
    assert(data(2,29)==0 && data(12,31)==365 && mese(366)==13);
    int offerte[]={58,45,59};
    Stagione s{31,0,0};
    assert(s.calcola(gp,2,0,offerte,3) && s.arrivo==45 && s.mercato);
    assert(s.calcola(gp,2,42,offerte,3) && s.arrivo==42 && !s.mercato);
    assert(s.calcola(gp,2,0,nullptr,0) && s.arrivo==59 && s.preparazione);
    assert(s.calcola(gp,0,0,offerte+2,1) && s.mercato && s.preparazione);
    for(int d=1;d<=365;++d){
        s.oggi=d;
        bool gara=std::binary_search(gp,gp+17,d);
        assert(s.calcola(gp,gara?3:1,0,nullptr,0));
        assert(s.arrivo==std::min(d+1,365));
    }
    gp[1]=gp[0];
    assert(!s.calcola(gp,1,0,nullptr,0));
    std::cout<<"Stagione 1997 OK\n";
}
