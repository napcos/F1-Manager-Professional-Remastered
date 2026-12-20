#pragma once
#include <array>
namespace officina {
constexpr int automobili=3, componenti=9, massimo=65535;
struct Garage {
    std::array<int, massimo+1> liberi{};
    std::array<int, componenti> scorte{};
    // L'indice è la matricola. -1 indica un pezzo occupato o in attesa.
    bool carica(const int* tipi, int n, const int* montati) {
        if(n<0 || n>massimo || !montati || (n && !tipi)) return false;
        liberi.fill(-1);
        scorte.fill(0);
        for(int id=1; id<=n; ++id){
            int tipo=tipi[id-1];
            if(tipo < -1 || tipo>=componenti) return false;
            liberi[id]=tipo;
            if(tipo>=0) ++scorte[tipo];
        }
        for(int k=0;k<automobili*componenti;++k){
            int id=montati[k];
            if(!id) continue;
            if(id<1 || id>n || liberi[id]!=k%componenti) return false;
            --scorte[liberi[id]];
            liberi[id]=-1;
        }
        return true;
    }
    bool cambia(int* montati,int autoId,int tipo,int id) {
        if(!montati || autoId<0 || autoId>=automobili || tipo<0 || tipo>=componenti ||
           id<0 || id>massimo || (id && liberi[id]!=tipo)) return false;
        auto& vecchio=montati[autoId*componenti+tipo];
        if(vecchio){
            liberi[vecchio]=tipo;
            ++scorte[tipo];
        }
        if(id){
            liberi[id]=-1;
            --scorte[tipo];
        }
        vecchio=id;
        return true;
    }
};
}
