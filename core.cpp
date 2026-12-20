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
