#include <algorithm>
#include <sstream>
#include <array>
#include <string>

// I record seguono l'ordine del lettore italiano in main.cpp e finance.hpp.
extern "C" int parse_people(const char* raw,int drivers,int* out){
    std::istringstream input(raw);
    std::string line;
    int count=0;
    while(std::getline(input,line)){
        if(!drivers && line.rfind("E\t",0)!=0)continue;
        if(count>=(drivers?59:76))return 0;
        if(!drivers){
            auto pos=line.find('\t',2);
            if(pos==std::string::npos || pos==2)return 0;
            line.erase(0,pos+1);
        }
        std::istringstream row(line);
        int id;
        if(drivers && (!(row>>id) || id!=count))return 0;
        int n=drivers?10:8;
        for(int i=0;i<n;++i)if(!(row>>out[i]) || out[i]<0)return 0;
        std::string extra;
        if(row>>extra)return 0;
        if(!drivers && (out[0]>5 || out[1]>19 || out[5]>5))return 0;
        out+=n;
        ++count;
    }
    return count==(drivers?59:76);
}

extern "C" int place_staff(int* heads,int person,int dept){
    if(dept<0 || dept>=5 || person<0 || person>=76 || heads[dept]==person)return 0;
    auto old=std::find(heads,heads+5,person);
    if(old!=heads+5)*old=heads[dept];
    heads[dept]=person;
    return 1;
}

// Regola sperimentale di rinnovo della 0.3.7.
extern "C" int renewal(int talent,int years,int salary,int points,int title){
    int demand=100+talent/10+2*(years-1);
    return salary>=90 && 8*salary+points+title>=10*demand;
}

// F1.EXE italiano, ramo manuale 0x8f6d4. I parametri vengono dalla ISO.
extern "C" int part_quote(const int* limits,const int* team,int engineer,
                          int material,int setting,int project,int supplier,int* out){
    if(engineer<1 || engineer>5 || material<1 || material>5 || setting<0 || setting>75 ||
       project<1 || project>5 || supplier<1 || supplier>5)return 0;
    int buildings=std::max(1,team[0]),workers=0,ranks=0;
    for(int k=1;k<=5;++k){
        workers+=team[k+2];
        ranks+=team[k+2]*k;
    }
    float avg=workers?float(ranks)/workers:0;
    float ratio=float(workers)/buildings;
    float crew=ratio<3 ? 4-ratio : ratio>8 ? 1+(ratio-8)*.2 : 1-(ratio-3)*.1;
    crew*=1-(avg-1)*.1;
    int tier=std::clamp(team[1]/20,1,5);
    float lead=std::max(1.,(3.5-.5*engineer)*(1.-.1*(tier-1)));
    double factor=(double(lead)+crew)*.5;
    int low=int(limits[0]*factor),high=int(limits[1]*factor);
    out[0]=material*(limits[2]+(limits[3]-limits[2])*setting/75);
    out[1]=std::max(1,low+(high-low)*setting/75);
    int input=(60*material+40*supplier)/100;
    int skill=(60*engineer+40*(team[2]/20))/100;
    int allocation=1+setting*5/76;
    out[2]=std::clamp((35*project+20*allocation+10*skill+35*input+50)/100,1,5);
    return 1;
}

// F1.EXE C826A–C852F. La disponibilità di riferimento serve
// per il calcolo degli interessati dopo assunzioni e licenziamenti.
extern "C" int interessati341(int rank,int level,int wage,int reference,int initial,int available){
    if(rank<1||rank>5||level<1||level>5||available<0||initial<0)return 0;
    int delta=(wage-reference)/1000;
    double percent;
    if(rank==level)percent=30+(delta<0?3:2)*delta;
    else if(rank<level){
        int base=30+10*(level-rank);
        percent=delta<0?base*(1+.05*delta):base+double(level)*delta/rank;
    }else{
        int base=30-5*(rank-level);
        percent=delta<0?base*(1+.05*delta):base+2*int((wage-reference)/(1000.*rank/level));
    }
    float fraction=std::clamp(percent*.01,0.,1.);
    return std::clamp(int(double(fraction)*initial)-(initial-available),0,available);
}

// CA195–CA2DA e 12AC6. Media su tutti gli addetti della fascia.
extern "C" int media341(int oldCount,int oldPay,int hired,int offer){
    if(hired<=0)return oldPay;
    float mean=float(1LL*oldCount*oldPay+1LL*hired*offer)/(oldCount+hired);
    return int(mean+.5);
}
