#include <algorithm>
#include <cstdint>
#include <chrono>
#include <cmath>

#include "motore/calendario1997.hpp"
extern "C" int next_day(int today,int stop,int step){
    return carriera::prossimo(today,stop,step);
}
extern "C" int season_date(int month,int day){
    return carriera::data(month,day);
}
extern "C" int settlement_month(int day){
    return day>=1 && day<=365 ? carriera::mese(day+1) : 0;
}
extern "C" int season_move(int day,const int* races,int step,int target,const int* due,int n,int* out){
    carriera::Stagione s{day,0,0};
    if(!out || !s.calcola(races,step,target,due,n)) return 0;
    out[0]=s.indice;
    out[1]=s.arrivo;
    out[2]=s.mercato;
    out[3]=s.preparazione;
    return 1;
}

extern "C" int sponsor_interest(int stars,int level){
    return std::clamp((stars==1?2:stars+2)-level+2,1,5);
}

extern "C" int loan(int principal,int months,int rate,int64_t* out){
    if(!out || principal<0 || months<1 || months>60 || rate<0 || rate>30) return 0;
    int64_t balance=principal;
    for(int i=0;i<months;i++){
        int capital=principal/months+(i<principal%months);
        *out++=capital;
        *out++=(balance*rate+600)/1200;
        balance-=capital;
        *out++=balance;
    }
    return months;
}

#if __has_include(<SDL3/SDL.h>) && !defined(USE_SDL2)
#include <SDL3/SDL.h>
extern "C" int video_version(){return 3;}
static bool draw(SDL_Renderer* r,SDL_Texture* t){return SDL_RenderTexture(r,t,nullptr,nullptr);}
#define OK(x) (x)
#else
// ABI SDL2 per le distribuzioni prive delle intestazioni SDL3.
struct SDL_Renderer;
struct SDL_Texture;
struct SDL_Rect;
extern "C" {
int video_version(){return 2;}
SDL_Texture* SDL_CreateTexture(SDL_Renderer*,uint32_t,int,int,int);
void SDL_DestroyTexture(SDL_Texture*);
int SDL_UpdateTexture(SDL_Texture*,const SDL_Rect*,const void*,int);
int SDL_SetTextureBlendMode(SDL_Texture*,int);
int SDL_SetTextureAlphaMod(SDL_Texture*,uint8_t);
int SDL_RenderCopy(SDL_Renderer*,SDL_Texture*,const SDL_Rect*,const SDL_Rect*);
void SDL_RenderPresent(SDL_Renderer*);
}
constexpr auto SDL_PIXELFORMAT_RGBA32=0x16762004u;
constexpr int SDL_TEXTUREACCESS_STATIC=0,SDL_BLENDMODE_BLEND=1;
static bool draw(SDL_Renderer* r,SDL_Texture* t){return SDL_RenderCopy(r,t,nullptr,nullptr)==0;}
#define OK(x) ((x)==0)
#endif

using Clock=std::chrono::steady_clock;
struct Screen {
    SDL_Renderer* renderer;
    SDL_Texture *current=nullptr,*previous=nullptr;
    int width=0,height=0;
    Clock::time_point start{};
    static void drop(SDL_Texture*& tex){
        if(tex) SDL_DestroyTexture(tex);
        tex=nullptr;
    }
    ~Screen(){drop(previous);drop(current);}
};
extern "C" Screen* screen_new(SDL_Renderer* r){return new Screen{r};}
extern "C" void screen_delete(Screen* s){delete s;}
extern "C" int screen_upload(Screen* s,const void* rgba,int w,int h,int fade){
    auto r=s->renderer;
    Screen::drop(s->previous);
    if(w!=s->width || h!=s->height) Screen::drop(s->current);
    if(fade && s->current){
        s->previous=s->current;
        s->current=nullptr;
        if(!OK(SDL_SetTextureBlendMode(s->previous,SDL_BLENDMODE_BLEND)))return 0;
    }
    if(!s->current)s->current=SDL_CreateTexture(r,SDL_PIXELFORMAT_RGBA32,SDL_TEXTUREACCESS_STATIC,w,h);
    if(!s->current || !OK(SDL_UpdateTexture(s->current,nullptr,rgba,w*4)))return 0;
    s->width=w;s->height=h;
    s->start=Clock::now();
    return 1;
}
extern "C" int screen_present(Screen* s){
    if(!s->current)return 0;
    if(!draw(s->renderer,s->current))return -1;
    if(s->previous){
        double t=std::chrono::duration<double>(Clock::now()-s->start).count()/0.16;
        if(t>=1) Screen::drop(s->previous);
        else if(!OK(SDL_SetTextureAlphaMod(s->previous,uint8_t(std::lround(255*(1-t*t*(3-2*t))))))
                || !draw(s->renderer,s->previous))return -1;
    }
    SDL_RenderPresent(s->renderer);
    return s->previous!=nullptr;
}

// Prestiti: annualità costante, addebito mensile in unità intere.
extern "C" int64_t installment354(int principal,int years,int rate){
    if(principal<=0 || principal>20000000 || years<1 || years>5 || rate<7 || rate>28) return 0;
    const float factor=float(1.L+rate*.01L);
    float power=factor;
    for(int i=1;i<years;i++) power*=factor;
    const float annual=float(static_cast<long double>(principal)*power*(factor-1.L)/(power-1.L));
    return int64_t(annual)/12;
}

extern "C" void bank354(int principal,int years,int level,int count,int64_t debt,
                        int64_t income,int64_t expenses,int64_t cash,int64_t* out){
    constexpr int groups[]={1,1,1,1,2,3,3,4,4,5,5};
    const int group=groups[std::clamp(level,0,10)];
    const auto deficit=std::max<int64_t>(0,expenses-income);
    const auto surplus=std::max<int64_t>(0,income-expenses);
    const auto liability=debt+deficit+std::max<int64_t>(0,-cash);
    auto percent=[&](int k){return int64_t(float((income+deficit)*.01L*k));};
    int band=1;
    if(!liability) band=surplus>percent(10)?1:surplus>percent(5)?2:3;
    else if(surplus>liability) band=4;
    else {
        band=5;
        while(band<10 && liability-surplus>=percent(10*(band-4))) ++band;
    }
    const int gap=band-group;
    int grade=gap<=0?1:gap==1?2:gap<=3?3:gap==4?4:5;
    const auto limit=percent(20);
    const auto ratio=limit>0?(principal+debt)/limit:5;
    grade=years==5?5:int(std::min<int64_t>(5,grade+std::max(0,years-2)+ratio));
    const int rate=std::min(28,5+2*grade+years-1+count);
    out[0]=rate;
    out[1]=installment354(principal,years,rate);
    out[2]=out[1]>0 && principal%1000==0 && count<25 && (grade<5 || ratio==0);
}

// Catalogo: classe di domanda, materiale, prezzo, lotto, sensibilità.
// La variazione usa il seme della carriera e resta stabile riaprendo il menu.
extern "C" int merchandise355(const int* product,unsigned seed,int id,int level,int active,
                              int material,int price,int lots,int64_t* out){
    const int tier=product[0],base=product[1],retail=product[2],lot=product[3],type=product[4];
    if(tier<1 || tier>5 || type<1 || type>5 || base<1 || retail<base || lot<1 || lot>1000 ||
       active<0 || active>=100 || material<base || material>=1000000 || price<retail-base+material ||
       price>=1000000 || lots<1 || int64_t(lots)*lot*material>=100000000) return 0;
    constexpr int low[]={0,70,50,30,20,5}, high[]={0,100,80,60,40,30};
    unsigned r=seed ^ (unsigned(id+1)*0x9e3779b9u);
    r=(r^(r>>16))*0x7feb352du;
    r=(r^(r>>15))*0x846ca68bu;
    r^=r>>16;
    int demand=low[tier]+int(r%(high[tier]-low[tier]+1));
    out[0]=demand;
    demand/=active+1;
    if(material==base) demand=demand*8/10;
    else {
        const float quality=std::min(150.f,100.f*(material-base)/base);
        if(quality<100) demand=int(demand*(1.L+quality/300.L));
        else demand=int((demand*4/3)*(1.L+(quality-100)/100.L));
    }
    const int bonus=3*std::clamp(level-2,1,5);
    demand=demand*(100+int((r>>12)%(bonus+1)))/100;
    constexpr int scale[]={0,1000,500,100,20,10};
    const int64_t full=int64_t(scale[type])*retail;
    const auto loss=int64_t(price-retail)*100;
    out[1]=std::clamp<int64_t>(demand*std::max<int64_t>(0,full-loss)/full,0,100);
    out[2]=lots*lot;
    out[3]=out[2]*material;
    return 1;
}

extern "C" int merchandise_sales355(int group,int lot,int demand,int stock){
    if(group<1 || group>5 || lot<1 || lot>1000 || demand<0 || demand>100 || stock<=0) return 0;
    return std::min(stock,(group*20*lot/16)*demand/100);
}

// F1.EXE 66C46. Il plafond diminuisce del lordo, anche con copertura parziale.
// Un plafond negativo rappresenta uno sconto senza limite.
extern "C" int64_t supplier356(int64_t gross,int percent,int64_t remaining){
    if(gross<=0 || percent<0 || percent>100) return 0;
    const auto covered=remaining<0?gross:std::min(remaining,gross);
    return covered/100*percent+covered%100*percent/100;
}

// 8BFB7: due distanze di gara più 80..120 giri. Estrazione ripetibile
// per mantenere lo stesso preventivo prima e dopo il caricamento.
extern "C" int fuel356(unsigned seed,int year,int gp,int laps){
    unsigned x=seed^unsigned(year)*0x9e3779b9u^unsigned(gp+1)*0x85ebca6bu;
    x=(x^(x>>16))*0x7feb352du;
    x=(x^(x>>15))*0x846ca68bu;
    return (2*laps+80+int((x^(x>>16))%41))*200;
}

// F1.EXE 90604..90900: controllo del credito sulla lavorazione,
// poi gestione e materiali per ogni esemplare. Solo i materiali sono coperti.
extern "C" int factory357(int price,int quantity,int quality,int percent,
                          int64_t remaining,int64_t balance,int64_t* out){
    if(price<0 || price>100000000 || quantity<0 || quantity>99 ||
       quality<1 || quality>5 || percent<0 || percent>100 || remaining< -1) return 0;
    const int64_t unit=quality*10000;
    int64_t credit=0;
    for(int i=0;i<quantity;i++){
        credit+=supplier356(unit,percent,remaining);
        if(remaining>0) remaining=std::max<int64_t>(0,remaining-unit);
    }
    out[0]=int64_t(price)*quantity;
    out[1]=10000*quantity;
    out[2]=unit*quantity;
    out[3]=credit;
    out[4]=out[0]+out[1]+out[2]-credit;
    out[5]=balance>=out[0]-1000000;
    return 1;
}

// F1.EXE C4D7C e C5498. La media promessa è troncata prima del confronto.
extern "C" int promise358(int stars,int interest,int races,int points){
    if(stars<1 || stars>5 || interest<1 || interest>5 || races<1 || races>17 ||
       points<races*std::max(1,stars-1) || points>16*races) return 0;
    const int average=points/races;
    const int band=average>10?5:average>6?4:average>2?3:average>1?2:1;
    return std::max(1,interest-(band>stars?2:band==stars?1:0));
}

// 4A0AC..4A1D8. Verifica unica alla fine della finestra concordata.
extern "C" int promise_result358(int races,int points,int completed,int earned){
    if(completed<races) return 0;
    return earned>=points?1:-1;
}
