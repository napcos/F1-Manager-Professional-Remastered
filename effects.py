"""Interazioni visive della carriera."""
from functools import lru_cache
import native
from PIL import Image,ImageDraw,ImageFilter
from hd import face

def page(view):
    key=view.screen
    return (key,view.room if key=='office' else view.department if key=='factory' else 0,
            view.editing,view.desk.dialog)

def focus(view,point):
    if point is None:return ('arrow',None)
    x,y=point
    item=native.hit(view.buttons,x,y)
    if not item:return ('arrow',None)
    if view.at_desk() and not view.desk.dialog:
        spot=view.desk.hit(x,y)
        if spot and item[:4]==spot[:4]:return ('help',None)
    return ('select',item[:4])

@lru_cache(maxsize=12)
def pointer(kind,size):
    im=Image.new('RGBA',(144,144))
    d=ImageDraw.Draw(im)
    gold='#ffcf57'
    points=[(5,5),(5,112),(32,87),(52,133),(75,123),(54,78),(91,78)]
    d.polygon(points,fill='white' if kind=='arrow' else gold,outline='#140e21',width=7)
    d.polygon([(14,28),(14,87),(30,70),(60,70)],fill='#6324aa')
    if kind=='help':
        d.ellipse((63,4,141,82),fill='#53158b',outline=gold,width=5)
        d.text((102,43),'?',font=face(56),fill='white',anchor='mm')
    return im.resize((size,size),Image.Resampling.LANCZOS)

def highlight(frame,box):
    if not box:return frame
    l,t,r,b=box
    h=b-t
    if h<4 or r-l<4:return frame
    pad=max(4,round(h*.14))
    ring=Image.new('RGBA',(r-l+2*pad,h+2*pad))
    d=ImageDraw.Draw(ring)
    d.rounded_rectangle((pad,pad,r-l+pad-1,h+pad-1),h//10 if r-l>18*h else min(h,r-l)//2,
        outline='#ffda74',width=max(2,h//23))
    frame.paste((255,153,34),(l-pad,t-pad,r+pad,b+pad),ring.getchannel('A').filter(ImageFilter.GaussianBlur(pad*.42)))
    frame.paste(ring,(l-pad,t-pad),ring)
    return frame

def opacity(elapsed):
    t=min(1,max(0,elapsed/.16))
    return round(255*t*t*(3-2*t))

class Cursors:
    def __init__(self,fn,new):
        import ctypes as c
        P,I=c.c_void_p,c.c_int
        self.new=new
        self.surface=(fn('CreateSurfaceFrom',P,I,I,I,P,I) if new else
                      fn('CreateRGBSurfaceWithFormatFrom',P,P,I,I,I,I,I))
        self.release=fn('DestroySurface' if new else 'FreeSurface',None,P)
        self.create=fn('CreateColorCursor',P,P,I,I)
        self.use=fn('SetCursor',c.c_bool if new else None,P)
        self.default=fn('GetDefaultCursor',P)()
        self.free=fn('DestroyCursor' if new else 'FreeCursor',None,P)
        self.cache={}
        self.last=None

    def set(self,kind,w,h):
        import ctypes as c
        size=min((24,32,40,48,64),key=lambda n:abs(n-36*min(w/1440,h/810)))
        key=kind,size
        if key==self.last:return
        if key not in self.cache:
            data=c.create_string_buffer(pointer(kind,size).tobytes())
            surf=(self.surface(size,size,0x16762004,data,4*size) if self.new else
                  self.surface(data,size,size,32,4*size,0x16762004))
            cur=None
            if surf:
                cur=self.create(surf,1,1)
                self.release(surf)
            self.cache[key]=cur
        cur=self.cache[key] or self.default
        if cur:self.use(cur)
        self.last=key

    def close(self):
        if self.default:self.use(self.default)
        for cur in self.cache.values():
            if cur:self.free(cur)
