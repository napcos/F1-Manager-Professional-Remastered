#include <cstdint>
#include <cstring>
#include <string>
#include <string_view>

#if __has_include(<SDL3/SDL.h>) && !defined(USE_SDL2)
#include <SDL3/SDL.h>
#else
// Solo campi usati dell'ABI pubblica SDL2.
union alignas(8) SDL_Event {
    uint32_t type;
    struct {uint32_t type,time,window; uint8_t event;} window;
    struct {uint32_t type,time,window,state; int32_t scancode;} key;
    struct {uint32_t type,time,window; char text[32];} text;
    struct {uint32_t type,time,window,which,state; int32_t x,y;} motion;
    struct {uint32_t type,time,window,which; uint8_t button,state,clicks,pad; int32_t x,y;} button;
    uint8_t padding[56];
};
extern "C" int SDL_WaitEvent(SDL_Event*);
extern "C" int SDL_PollEvent(SDL_Event*);
extern "C" int SDL_WaitEventTimeout(SDL_Event*,int);
#endif

enum Kind {Ignore,Quit,Key,Text,Motion,Down,Up,Blur,Refresh};
struct Input { int kind,code; double x,y; const char* text; };

// Testo UTF-8 valido fino alla chiamata successiva sullo stesso thread.
extern "C" int read_input(Input* out,int timeout){
    SDL_Event e{};
    bool ready=timeout<0?SDL_WaitEvent(&e):timeout==0?SDL_PollEvent(&e):SDL_WaitEventTimeout(&e,timeout);
    *out={};
    if(!ready)return 0;
    static thread_local std::string text;
    switch(e.type){
#ifdef SDL_MAJOR_VERSION
    case SDL_EVENT_QUIT:case SDL_EVENT_WINDOW_CLOSE_REQUESTED:out->kind=Quit;break;
    case SDL_EVENT_WINDOW_MOUSE_LEAVE:case SDL_EVENT_WINDOW_FOCUS_LOST:out->kind=Blur;break;
    case SDL_EVENT_WINDOW_EXPOSED:case SDL_EVENT_WINDOW_RESIZED:
    case SDL_EVENT_WINDOW_PIXEL_SIZE_CHANGED:case SDL_EVENT_WINDOW_RESTORED:
    case SDL_EVENT_WINDOW_SHOWN:out->kind=Refresh;break;
    case SDL_EVENT_KEY_DOWN:out->kind=Key;out->code=e.key.scancode;break;
    case SDL_EVENT_TEXT_INPUT:
        text=e.text.text?e.text.text:"";
        out->kind=Text;out->text=text.c_str();break;
    case SDL_EVENT_MOUSE_MOTION:
        out->kind=Motion;out->x=e.motion.x;out->y=e.motion.y;break;
    case SDL_EVENT_MOUSE_BUTTON_DOWN:case SDL_EVENT_MOUSE_BUTTON_UP:
        out->kind=e.type==SDL_EVENT_MOUSE_BUTTON_DOWN?Down:Up;
#else
    case 0x100:out->kind=Quit;break;
    case 0x200:
        out->kind=e.window.event==14?Quit:(e.window.event==11||e.window.event==13?Blur:Refresh);
        break;
    case 0x300:out->kind=Key;out->code=e.key.scancode;break;
    case 0x303:
        text.assign(e.text.text,strnlen(e.text.text,32));
        out->kind=Text;out->text=text.c_str();break;
    case 0x400:out->kind=Motion;out->x=e.motion.x;out->y=e.motion.y;break;
    case 0x401:case 0x402:
        out->kind=e.type==0x401?Down:Up;
#endif
        out->code=e.button.button;out->x=e.button.x;out->y=e.button.y;break;
    }
    return 1;
}

extern "C" int hit_box(const double* boxes,int n,double x,double y,int reverse){
    for(int i=0;i<n;++i){
        int j=reverse?n-1-i:i;
        auto b=boxes+4*j;
        if(b[0]<=x && x<b[2] && b[1]<=y && y<b[3])return j;
    }
    return -1;
}

extern "C" const char* menu_key(const char* screen,int key,int focus,int saved,int* value){
    std::string_view page(screen);
    *value=0;
    if(page=="home" || page=="difficulty"){
        if(key==81 || key==82){*value=key==81?1:-1;return "focus";}
        if(key==40 && focus>=0 && focus<4){
            if(page=="difficulty"){*value=focus;return "level";}
            static const char* commands[]={"new","continue","load","quit"};
            return commands[focus];
        }
        if(page=="home" && key==17)return "new";
        if(page=="home" && key==6)return saved?"load":"new";
    }
    if(page=="office"){
        switch(key){
        case 12:*value=-1;return "engineers";
        case 6:return "calendar";
        case 18:return "toggle_art";
        case 9:return "factory";
        case 22:return "sponsors";
        case 5:return "ledger";
        case 19:return "manage";
        }
    }
    if(page=="factory" && (key==79||key==80)){
        *value=(focus+(key==79?1:4))%5;return "department";
    }
    return nullptr;
}
