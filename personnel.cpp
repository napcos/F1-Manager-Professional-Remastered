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

// F1.EXE 729AF, 73881 e 73E04. Il valore della proposta e quello
// del contratto in corso usano i livelli delle rispettive scuderie.
namespace {
using Importo=long long;
Importo pacchetto(int livello,int paga,int punto,int titolo,int quote){
    float peso=float(livello*.025);
    return paga+16LL*std::max(0,livello-4)*punto+Importo(titolo*(long double)peso)
           +80000LL*livello*quote;
}
}
static int reazione(Importo* s,Importo valore){
    auto &a=s[5],&b=s[6],&c=s[7],&d=s[8];
    Importo passo=a/20;
    if((s[0]<d&&10*s[0]<7*s[12])||valore<=s[9])s[10]=5;
    else if(valore>=a)s[10]=1;
    else if(valore>=b){
        a+=passo;b+=passo/2;c+=passo/2;d+=passo;s[10]=2;
    }else if(valore>=c){
        b+=passo/2;c+=passo;a-=passo/2;d+=passo;s[10]=3;
    }else if(valore>=d){
        b-=passo/2;d+=passo;s[10]=4;
    }else s[10]=5;
    if(s[10]==3)c=std::min(b,c);
    b=std::max(b,c);a=std::max(a,b);d=std::min(d,c);
    s[9]=valore;
    return 1;
}
// Stato: salario, punto, titolo, stagioni, quote, quattro soglie,
// ultima proposta, reazione, valore corrente, salario di partenza.
extern "C" int trattativa343(Importo* s,const int* p,int azione,unsigned seed){
    if(!s||!p)return 0;
    const auto [livello,origine,qualifica,esperienza,tratto,eta]=
        std::array<int,6>{p[0],p[1],p[2],p[3],p[4],p[5]};
    if(azione==0){
        auto richiesta=pacchetto(origine,s[0],s[1],s[2],s[4]);
        auto scala=[&](double k){richiesta=Importo(richiesta*k);};
        if(qualifica==5)scala(1.1);
        if(esperienza>10)scala(1.1);
        if(!esperienza)scala(.85);
        if(tratto==1)scala(1.15);
        if(tratto==2)scala(1.05);
        if(tratto==4)scala(.95);
        if(tratto==5)scala(.85);
        for(int soglia:{60,55,50})if(eta>soglia)scala(.9);
        int divario=origine-livello;
        if(divario>3)scala(divario>5?1.3:divario==5?1.2:1.1);
        if(s[5]>0&&richiesta>s[5]){
            seed=seed*1103515245u+12345u;
            int tiro=std::min(20u,((seed>>16)&32767)*21/32767);
            richiesta=s[5]*(90+tiro)/100;
        }
        s[5]=richiesta;s[6]=richiesta*9/10;s[7]=richiesta*8/10;
        s[8]=s[9]=richiesta*7/10;s[12]=s[0];
    }else if(s[10]==1||s[10]==5)return 0;
    else if(azione>=-5&&azione<=5){
        int k=std::abs(azione)-1;
        constexpr Importo passi[]={10000,500,10000,1,1};
        constexpr Importo limiti[]={90000000,10000000,90000000,4,9};
        s[k]=std::clamp(s[k]+(azione>0?1:-1)*passi[k],k==3?1LL:0LL,limiti[k]);
    }else if(azione!=6)return 0;
    auto valore=s[11]=pacchetto(livello,s[0],s[1],s[2],s[4]);
    s[10]=0;
    if(azione!=6)return 1;
    return reazione(s,valore);
}

// 7682B, 71C0F e 33671. La prima riapertura è dopo due cambi di mese.
// Usiamo il mese assoluto per evitare doppi decrementi al caricamento.
extern "C" int attesa343(int anno,int mese,int riapertura){
    int oggi=anno*12+mese-1;
    return riapertura<0?oggi+2:std::max(0,riapertura-oggi);
}

// F1.EXE 729AF e 72BFC. Stato condiviso con la trattativa tecnica.
// Ruoli 1 e 2 titolari, da 3 a 5 collaudatori.
static Importo valorePilota(const Importo* s,int livello,int ruolo,int talento){
    if(ruolo>=3)return s[0];
    const float peso=float(livello*(ruolo==1?.025:1./60)*talento*.01);
    return s[0]+16LL*std::max(0,livello-4)*s[1]+Importo(s[2]*(long double)peso);
}

extern "C" int pilota344(Importo* s,const int* p,int azione){
    if(!s||!p||s[4]<1||s[4]>5)return 0;
    int ruolo=std::min(3,int(s[4]));
    int livello=p[0],origine=p[1],precedente=p[2],talento=p[3];
    if(azione==0){
        auto r=valorePilota(s,origine,precedente,talento);
        auto scala=[&](double k){r=Importo(r*k);};
        constexpr double risultati[]={1.,1.35,1.25,1.2,1.15,1.1,1.05};
        if(p[10]>=1&&p[10]<=6)scala(risultati[p[10]]);
        if(p[11]&&p[12]>1)scala(1.2);
        int merito=(40*talento+20*p[4]+15*p[5]+25*p[6])/100;
        scala(merito>=95?1.2:merito>=90?1.15:merito>=85?1.1:merito>=80?1.05:
              merito<=10?.7:merito<=20?.75:merito<=30?.8:merito<=40?.85:
              merito<=50?.9:merito<=60?.95:1.);
        if(p[13]>0)scala(1.+.003*(p[14]/p[13])*p[13]);
        if(p[7]>90)scala(1.1);
        if(p[7]<50)scala(.9);
        if(p[7]<30)scala(.9);
        constexpr double personalita[]={1.,1.15,1.05,1.,.95,.85};
        if(p[8]>=1&&p[8]<=5)scala(personalita[p[8]]);
        for(int soglia:{30,32,34,36})if(p[9]>soglia)scala(soglia==36?.8:.9);
        if(precedente){
            constexpr double cambio[]={1.3,1.1,1.,.9,.7};
            scala(cambio[precedente-ruolo+2]);
        }
        int gap=origine-livello;
        if(gap>1)scala(gap>6?1.8:1.+.1*(gap-1));
        if(ruolo==3)s[1]=s[2]=0;
        s[5]=r;s[6]=r*9/10;s[7]=r*8/10;s[8]=s[9]=r*7/10;s[12]=s[0];
    }else if(s[10]==1||s[10]==5)return 0;
    else if(azione>=-4&&azione<=4){
        int k=std::abs(azione)-1;
        if(ruolo==3&&(k==1||k==2))return 0;
        constexpr Importo passo[]={100000,1000,100000,1};
        constexpr Importo massimo[]={99000000,999000,99000000,3};
        s[k]=std::clamp(s[k]+(azione>0?1:-1)*passo[k],k==3?1LL:0LL,massimo[k]);
    }else if(azione!=6)return 0;
    s[10]=0;
    s[11]=valorePilota(s,livello,ruolo,talento);
    return azione==6?reazione(s,s[11]):1;
}

// Firma valida se il posto e il pilota sono ancora liberi.
extern "C" int firma344(const Importo* s,int occupati,int vincolato,int anno){
    if(!s||s[10]!=1||s[4]<1||s[4]>5||s[3]<1||s[3]>3||vincolato||
       (occupati&(1<<(s[4]-1))))return 0;
    return anno+int(s[3]);
}

// Ruolo, pilota, prima e ultima stagione, salario, premio punto e titolo.
// Restituisce gli impegni dei collaudatori e i posti già assegnati.
extern "C" int organico344(int anno,const Importo* righe,int n,Importo* out){
    if(n<0||n>8||!out)return 0;
    int posti[2]{};
    unsigned long long piloti=0;
    for(int i=0;i<n;++i,righe+=7){
        if(righe[0]<1||righe[0]>5||righe[1]<0||righe[1]>=59||
           righe[2]<1997||righe[2]>anno+1||righe[3]<anno||righe[3]<righe[2]||
           righe[3]-righe[2]>2)return 0;
        for(int k=4;k<7;k++)if(righe[k]<0||righe[k]>1000000000)return 0;
        int ruolo=righe[0],inizio=righe[2],fine=righe[3],bit=1<<(ruolo-1);
        auto id=1ULL<<righe[1];
        if(piloti&id)return 0;
        piloti|=id;
        if(inizio<=anno){
            if(ruolo<3||(posti[0]&bit))return 0;
            posti[0]|=bit;
            out[0]+=righe[4]/12;
        }
        if(fine>anno){
            if(posti[1]&bit)return 0;
            posti[1]|=bit;
            if(ruolo>=3){
                out[1]+=righe[4];
                out[2]+=righe[4]*(fine-anno);
            }
        }
    }
    out[3]=posti[1];
    return 1;
}
