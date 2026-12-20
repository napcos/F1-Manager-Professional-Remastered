#include <cstdint>
#include <algorithm>
#include <numeric>
using Money=int64_t;
extern "C" int generated_pay(int talent,int experience,int form,int focus){
    int score=(40*talent+20*experience+25*form+15*focus)/100;
    return score*4000+500000*(talent>80)+2000000*(talent>95)+2000000*(talent==100);
}
extern "C" int draw_salary(uint32_t* seed,int low,int high){
    *seed=1103515245u*(*seed)+12345u;
    Money raw=(*seed>>16)&32767;
    return int(std::min<Money>(high,low+raw*(Money(high)-low+1)/32767));
}
extern "C" void driver_costs(const Money* data,int months,int champion,Money* out){
    for(int k=0;k<2;k++,data+=4){
        *out++=months*(data[0]/12);
        *out++=data[1]*data[3];
        *out++=(champion==k?data[2]:0);
    }
}
extern "C" Money payroll(const Money* annual,int n){
    Money sum=0;
    for(int i=0;i<n;++i)sum+=annual[i]/12;
    return sum;
}
extern "C" void forecast(const Money* values,int months,Money* out){
    out[0]=values[0];
    out[1]=std::accumulate(values+1,values+7,Money{0});
    out[2]=values[7]*months;
    out[3]=values[8]*months;
    out[4]=values[9]*values[10];
}
extern "C" void balance(const Money* budget,const Money* payments,int n,Money initial,Money loan,Money* out){
    out[0]=std::accumulate(payments,payments+n,Money{0});
    out[1]=std::accumulate(budget+1,budget+5,out[0]);
    out[2]=initial+budget[0]+loan-out[1];
}

// Quote di fine mese. I resti dello sponsor sono distribuiti lungo l'anno.
extern "C" void close_month(Money annual,int month,Money drivers,Money mechanics,
                            Money engineers,Money previous,Money* out){
    Money income=annual*month/12-annual*(month-1)/12;
    out[0]=income;
    out[1]=drivers;
    out[2]=mechanics;
    out[3]=engineers;
    out[4]=previous+income-drivers-mechanics-engineers;
}

// Proiezione delle sole voci contrattuali, senza movimenti sul conto.
extern "C" int contract_summary(const Money* data, Money* out){
    const Money month=data[0],annual=data[1],balanceNow=data[2];
    if(month<1||month>13||annual<0||annual>1000000000000LL)return 0;
    for(int i=3;i<6;i++)if(data[i]<0||data[i]>1000000000000LL)return 0;
    out[0]=annual-annual*(month-1)/12;
    out[1]=(data[3]+data[4]+data[5])*(13-month);
    out[2]=balanceNow+out[0]-out[1];
    out[3]=out[4]=0;
    for(int j=6;j<12;j+=3){
        Money salary=data[j],rate=data[j+1],years=data[j+2];
        if(salary<0||salary>1000000000000LL||rate<0||rate>200||years<0||years>3)return 0;
        Money amount=years?salary*rate/100:0;
        out[5+(j-6)/3]=amount;
        out[3]+=amount;
        out[4]+=amount*years;
    }
    return 1;
}
