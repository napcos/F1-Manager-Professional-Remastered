import native
from career import Career
from effects import pointer,focus,highlight,opacity
from pathlib import Path
from window import run
import sys,tempfile,os,ctypes as C,struct

assert [opacity(t) for t in (0,.08,.16,.3)]==[0,128,255,255]
for size in [24,32,40,48,64]:
    assert len({pointer(k,size).tobytes() for k in ('arrow','select','help')})==3
with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    out=a.render(1280,720)
    assert focus(a,(1,1))==('arrow',None)
    kind,box=focus(a,(640,330))
    assert kind=='select'
    assert highlight(out.copy(),box).tobytes()!=out.tobytes()
    a.team=2
    a.start()
    for room in range(2):
        a.room=room
        a.render(1280,720)
        for l,y,r,b,*_ in a.desk.spots:
            assert focus(a,((l+r)//2,(y+b)//2))==('help',None)
    a.room=0
    try:lib=C.CDLL('libSDL3.so.0' if native.version==3 else 'libSDL2-2.0.so.0')
    except OSError:lib=None
    if lib:
        os.environ.update(SDL_VIDEO_DRIVER='dummy',SDL_VIDEODRIVER='dummy',F1MAN_RENDERER='software')
        base=a.render
        step=0
        def render(w,h):
            global step
            frame=base(w,h)
            l,y,r,b,*_=next(z for z in a.desk.spots if z[-1]==('phone',0))
            def push(k,m=1):
                e=C.create_string_buffer(128)
                if native.version==3:
                    lib.SDL_PushEvent.restype=C.c_bool
                    struct.pack_into('I20xB3xff',e,0,k,m,(l+r)//2,(y+b)//2)
                else:struct.pack_into('I12xB3xii',e,0,k,m,(l+r)//2,(y+b)//2)
                assert lib.SDL_PushEvent(e)==1
            if step==0:
                push(0x400,0)
                push(0x401)
            elif step==1:
                if not a.desk.held:return frame
                assert a.desk.hot[4]=='Banca / Sponsor'
                push(0x402)
            elif step==2:
                assert not a.desk.held and not a.desk.dialog
                push(0x401)
                push(0x402)
            elif step==3:
                assert a.desk.dialog=='phone'
                push(0x401,3)
            elif step==4:
                assert not a.desk.dialog
                push(0x401,3)
            else:
                assert a.desk.dialog=='Banca / Sponsor'
                push(0x100)
            step+=1
            return frame
        a.render=render
        run(a,1280,720)
        assert step>=6
print('Effetti e puntatore OK')
