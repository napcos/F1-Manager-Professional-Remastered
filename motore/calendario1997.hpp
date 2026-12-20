#pragma once
#include <algorithm>
namespace carriera {
constexpr int inizio[]={1,32,60,91,121,152,182,213,244,274,305,335,366};
inline int mese(int giorno){
    return int(std::upper_bound(inizio,inizio+13,giorno)-inizio);
}
inline int data(int m,int g){
    if(m<1 || m>12 || g<1 || g>inizio[m]-inizio[m-1]) return 0;
    return inizio[m-1]+g-1;
}
inline int prossimo(int oggi,int limite,int passo){
    if(oggi<1 || oggi>=365 || passo<0 || passo>3 || limite<oggi || limite>365) return oggi;
    if(oggi==limite) return oggi+(passo==3);
    if(passo==3) return oggi;
    if(passo==1) return oggi+1;
    int m=mese(oggi);
    if(passo==2 && m<12)
        return std::min({limite,inizio[m]+oggi-inizio[m-1],inizio[m+1]-1});
    return limite;
}
struct Stagione {
    int oggi, indice, arrivo;
    bool mercato=false, preparazione=false;
    bool calcola(const int* gp,int passo,int destinazione,const int* offerte,int n){
        if(!gp || oggi<1 || oggi>365 || n<0 || (n && !offerte)) return false;
        for(int i=0;i<17;i++)
            if(gp[i]<1 || gp[i]>365 || (i && gp[i]<=gp[i-1])) return false;
        indice=int(std::lower_bound(gp,gp+17,oggi)-gp);
        int gara=indice<17 ? gp[indice] : 365;
        arrivo=prossimo(oggi,gara,passo);
        if(destinazione) arrivo=std::clamp(destinazione,oggi,arrivo);
        int avviso=gara-3;
        if(indice<17 && avviso>oggi) arrivo=std::min(arrivo,avviso);
        mercato=false;
        for(int i=0;i<n;++i){
            if(offerte[i]>oggi && offerte[i]<=arrivo){
                mercato=true;
                arrivo=offerte[i];
            }
        }
        preparazione=indice<17 && arrivo>oggi && arrivo==avviso;
        return true;
    }
};
}
