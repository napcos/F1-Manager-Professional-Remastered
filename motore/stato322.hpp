#pragma once
#include "calendario1997.hpp"
#include <array>
#include <string_view>

namespace carriera {
struct Stato {
    int squadra, primo, secondo;
    int giorno=1;
    std::array<int,9> piano{};

    bool formazione(const int* titolari=nullptr) const {
        if(squadra<0 || squadra>=19 || primo<0 || primo>=59 ||
           secondo<0 || secondo>=59 || primo==secondo) return false;
        if(titolari){
            for(int i=0;i<38;++i)
                if(i/2!=squadra && (titolari[i]==primo || titolari[i]==secondo)) return false;
        }
        return true;
    }
    bool leggiData(std::string_view s){
        if(s.size()!=10 || s[4]!='-' || s[7]!='-') return false;
        for(int i:{0,1,2,3,5,6,8,9}) if(s[i]<'0'||s[i]>'9') return false;
        int y=0;
        for(int i=0;i<4;i++)y=y*10+s[i]-'0';
        if(y<1997)return false;
        bool leap=y%4==0&&(y%100!=0||y%400==0);
        if(leap&&s.substr(5)=="02-29"){giorno=60;return true;}
        giorno=data(10*(s[5]-'0')+s[6]-'0',10*(s[8]-'0')+s[9]-'0');
        if(leap&&giorno>=60)++giorno;
        return giorno!=0;
    }
};
}
