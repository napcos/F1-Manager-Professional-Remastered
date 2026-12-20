import os,sys,struct,tempfile,ctypes as C,json
from pathlib import Path
from datetime import date
import native
from career import Career,VERSION
from season import race_alert
from window import run
os.environ.update(SDL_VIDEO_DRIVER='dummy',SDL_VIDEODRIVER='dummy',F1MAN_RENDERER='software')
new=native.version==3
lib=C.CDLL('libSDL3.so.0' if new else 'libSDL2-2.0.so.0')
lib.SDL_PushEvent.restype=C.c_bool if new else C.c_int
with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    base=a.render
    seq=[(1,1,'tick',1),(1,2,'tick',2),(2,2,'room',1),(2,2,'tick',2),(2,28,'tick',1),(3,1,'tick',1),(3,2,'tick',2),(3,3,'tick',1)]
    step=0
    def render(w,h):
        global step
        frame=base(w,h)
        if step==len(seq):
            assert a.screen=='rampa' and a.season.today==date(1997,3,3)
            e=C.create_string_buffer(128)
            struct.pack_into('I',e,0,0x100)
            assert lib.SDL_PushEvent(e)
            step+=1
            return frame
        m,d,cmd,n=seq[step]
        assert a.screen=='office' and a.season.today==date(1997,m,d),(step,a.screen,a.season.today)
        if step>=4:assert race_alert(a)
        box=next(b for b in a.buttons if b[-1]==(cmd,n))
        x,y=(box[0]+box[2])//2,(box[1]+box[3])//2
        for kind in (0x400,0x401,0x402):
            e=C.create_string_buffer(128)
            struct.pack_into('I20xB3xff' if new else 'I12xB3xii',e,0,kind,1,x,y)
            assert lib.SDL_PushEvent(e)
        step+=1
        return frame
    a.render=render
    run(a,1280,720)
    a.render=base
    a.refresh()
    a.start(0)
    assert a.season.today==date(1997,3,3)
    a.start()
    a.action('calendar',0)
    a.action('go_day',date(1997,1,31))
    a.action('tick',2)
    assert a.season.today==date(1997,2,28)
    a.action('office',0)
    for original in range(2):
        for room in range(2):
            a.room=room
            for w in (1280,1920,2560,3840):
                frame=a.render(w,w*9//16)
                for x,y,r,b,op in a.buttons:
                    if op[0]=='tick':
                        if not original and not room:
                            assert all(r<=l or x>=right or b<=top or y>=bottom for l,top,right,bottom,*_ in a.desk.spots)
                        assert native.hit(a.buttons,(x+r)//2,(y+b)//2)[-1]==op
                        assert not a.desk.hit((x+r)//2,(y+b)//2),(room,original,w,x,y,r,b,a.desk.hit((x+r)//2,(y+b)//2))
                if len(sys.argv)>2 and w==1920 and not original:
                    frame.save(Path(sys.argv[2])/(('Sviluppo' if room else 'Ufficio')+'-'+VERSION+'.png'))
        a.action('toggle_art',0)
    for i,day in enumerate(a.season.dates):
        a.season.reset(day.isoformat())
        a.action('room',2)
        assert a.track==i
        a.render(1280,720)
        assert a.screen=='rampa' and any(z[-1]==('load_page',0) for z in a.buttons)
        a.action('room',0)
    print('Clic SDL, giorno, mese, avviso e salvataggio OK')
