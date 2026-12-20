import os,ctypes as c,struct
import native as n
os.environ.update(SDL_VIDEODRIVER='dummy',SDL_VIDEO_DRIVER='dummy')
new=n.version==3
sdl=c.CDLL('libSDL3.so.0' if new else 'libSDL2-2.0.so.0')
sdl.SDL_Init.restype=sdl.SDL_PushEvent.restype=c.c_bool if new else c.c_int
assert sdl.SDL_Init(0x20)==(1 if new else 0)
try:
    e=n.Input()
    def send(data,kind):
        buf=c.create_string_buffer(128)
        buf.raw=data
        assert sdl.SDL_PushEvent(buf)==1
        for i in range(50):
            if n.read(e,10) and e.kind==kind:return
        raise AssertionError(kind)
    send(struct.pack('I20xI' if new else 'I12xI',0x300,40),n.KEY)
    assert e.code==40 and n.menu_key('home',e.code,0,False)==('new',0)
    raw=c.create_string_buffer('Città'.encode())
    send(struct.pack('I20xP',0x303,c.addressof(raw)) if new else struct.pack('I8x32s',0x303,raw.value),n.TEXT)
    assert e.text.decode()=='Città'
    assert n.menu_key('factory',80,0,False)==('department',4)
    boxes=[(0,0,10,10,'A'),(2,2,6,6,'B')]
    assert n.hit(boxes,2,2)==boxes[1] and n.hit(boxes,2,2,False)==boxes[0]
    assert n.hit(boxes,10,2) is None
finally:
    sdl.SDL_Quit()
print('Input SDL, testo UTF-8 e selezione OK')
