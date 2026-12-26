"""Backend SDL3 con fallback SDL2. Nessun polling continuo a schermo fermo."""
import ctypes as C
import os
import time

def gear_position(buttons,selected,x,control='gear'):
    # Mantieni il rapporto selezionato anche se il mouse cambia riga.
    count=95 if control=="brakes" else 65
    start=selected//count*count
    for _,_,right,_,(cmd,n) in buttons:
        if cmd==control and start<=n<start+count and x<right:return n
    return start+count-1

def run(view,width,height,once=False):
    import native
    versions=[native.version]
    for version in versions:
        try:
            if os.name=='nt':
                from pathlib import Path
                lib=C.CDLL(str(Path(__file__).with_name('SDL2.dll')))
            else:lib=C.CDLL({3:'libSDL3.so.0',2:'libSDL2-2.0.so.0'}[version])
            break
        except OSError:
            continue
    else:
        raise RuntimeError('Installare SDL3 o SDL2')
    new=version==3
    I,P,S,B=C.c_int,C.c_void_p,C.c_char_p,C.c_bool
    status=B if new else I
    def fn(name,result,*args):
        f=getattr(lib,'SDL_'+name)
        f.restype=result
        f.argtypes=args
        return f
    error=fn('GetError',S)
    def require(ok):
        if not ok: raise RuntimeError(error().decode(errors='replace'))
    def check(code):
        require(code if new else code==0)
    if os.name=='nt':fn('SetMainReady',None)()
    check(fn('Init',status,C.c_uint32)(0x20))
    from pathlib import Path
    title=('F1man '+Path(__file__).with_name('VERSION').read_text().strip()+' | HD').encode()
    if new:
        win=fn('CreateWindow',P,S,I,I,C.c_uint64)(title,width,height,32)
    else:
        win=fn('CreateWindow',P,S,I,I,I,I,I)(title,0x2fff0000,0x2fff0000,width,height,32)
    require(win)
    driver=os.getenv('F1MAN_RENDERER','').encode() or None
    renderer=fn('CreateRenderer',P,P,S)(win,driver) if new else fn('CreateRenderer',P,P,I,I)(win,-1,0)
    require(renderer)
    getsize=fn('GetWindowSize',B if new else None,P,P,P)
    full=fn('SetWindowFullscreen',status,P,B if new else I)
    pressed=None
    drag=None
    def in_office():
        return hasattr(view,'at_desk') and view.at_desk()
    def pointer():
        return event.x,event.y
    def target(x,y):
        row=native.hit(view.buttons,x,y)
        return row[4] if row else None
    keys={79:('step',1),80:('step',-1),75:('step',-50),78:('step',50),
          16:('mode',1),19:('palette',1),18:('palette',-1),9:('full',0),
          68:('full',0),44:('clean',0),46:('zoom',1),45:('zoom',-1)}
    keys.update({30+i:('section',i) for i in range(5)})
    editor=hasattr(view,'body')
    if editor:
        if new:require(fn('StartTextInput',B,P)(win))
        else:fn('StartTextInput',None)()
        keys={79:('cursor',1),80:('cursor',-1),42:('back',0),76:('del',0),
              40:('text',chr(10)),68:('full',0),75:('step',-1),78:('step',1)}
    event=native.Input()
    career=hasattr(view,'desk')
    if career:
        from effects import Cursors,focus,highlight,page
        cursors=Cursors(fn,new)
    point=None
    screen=native.create(renderer)
    previous=False
    last_page=None
    fades=os.getenv('F1MAN_TRANSITIONS','1')!='0'
    fullscreen=False
    dirty=True
    try:
        while True:
            if dirty:
                w,h=I(),I()
                getsize(win,C.byref(w),C.byref(h))
                W,H=w.value,h.value
                if W>=100 and H>=100:
                    frame=view.render(W,H)
                    dest=page(view) if career else None
                    if career:
                        kind,box=focus(view,point)
                        cursors.set(kind,W,H)
                        highlight(frame,box)
                    require(native.upload(screen,frame.convert('RGBA').tobytes(),W,H,
                                          int(fades and dest!=last_page)))
                    last_page=dest
                dirty=False
                redraw=True
            else:redraw=False
            if redraw or previous:
                state=native.present(screen)
                require(state>=0)
                previous=bool(state)
            if once:return
            if pressed and in_office() and not view.desk.held:
                delay=pressed[1]-time.monotonic()
                if delay<=0 or not native.read(event,max(1,int(delay*1000))):
                    view.desk.held=True
                    dirty=True
                    continue
            elif career and view.screen=='viaggio':
                remaining=view.arrival-time.monotonic()
                if remaining<=0:
                    view.action('arrive',0);dirty=True;continue
                if not native.read(event,15 if previous else max(1,int(remaining*1000))):continue
            elif previous:
                if not native.read(event,15):continue
            else:require(native.read(event,-1))
            while True:
                typ=event.kind
                cmd=None
                if drag is not None:
                    if typ==native.MOTION:
                        pos=gear_position(view.buttons,drag[1],event.x,drag[0])
                        if getattr(view,preview)!=pos:
                            setattr(view,preview,pos)
                            dirty=True
                    elif typ==native.UP and event.code==1:
                        cmd=(drag[0],gear_position(view.buttons,drag[1],event.x,drag[0]))
                        setattr(view,preview,None)
                        drag=None
                    elif typ in (native.KEY,native.BLUR,native.DOWN,native.REFRESH):
                        setattr(view,preview,None)
                        drag=None
                        dirty=True
                if typ==native.QUIT:
                    if not editor or view.can_exit():return
                    dirty=True
                if typ==native.KEY:
                    pressed=None
                    if in_office():view.desk.held=False
                    scan=event.code
                    if career:point=None
                    if career and scan==66:
                        fades=not fades
                        dirty=True
                    elif scan==41:
                        if hasattr(view,'back') and view.back():dirty=True
                        elif not editor or view.can_exit():return
                        else:dirty=True
                    elif hasattr(view,'keyboard') and not view.editing:
                        cmd=view.keyboard(scan)
                    else:cmd=keys.get(scan)
                elif editor and getattr(view,'editing',True) and typ==native.TEXT:
                    raw=event.text
                    if raw:cmd=('text',raw.decode('utf-8','replace'))
                elif typ==native.MOTION and hasattr(view,'hover'):
                    if career:
                        old=focus(view,point)
                        point=pointer()
                        kind,box=focus(view,point)
                        cursors.set(kind,W,H)
                        if (kind,box)!=old:dirty=True
                    if view.hover(*pointer()):dirty=True
                elif typ==native.DOWN:
                    x,y=pointer()
                    if career:point=(x,y)
                    mouse=event.code
                    if mouse==3:
                        if in_office():
                            spot=view.desk.hit(x,y)
                            if view.desk.dialog:cmd=('close_dialog',0)
                            elif spot:cmd=('help_object',spot[4])
                            elif view.hints:cmd=('help',0)
                            else:cmd=('home',0)
                        elif hasattr(view,'back'):
                            view.back()
                            dirty=True
                    elif mouse==1:
                        op=target(x,y)
                        if in_office() and not view.desk.dialog and not view.desk.shortcuts and (op is None or view.desk.hit(x,y)):
                            pressed=(op,time.monotonic()+.28)
                        elif view.clean:cmd=('clean',0)
                        elif career and op and op[0] in ('gear','mix','brakes'):
                            drag=op
                            preview=op[0]+'_preview'
                            setattr(view,preview,op[1])
                            dirty=True
                        else:cmd=op
                elif typ==native.UP and pressed and event.code==1:
                    if in_office():
                        if not view.desk.held and time.monotonic()<pressed[1] and pressed[0]==target(*pointer()):
                            cmd=pressed[0]
                        view.desk.held=False
                        dirty=True
                    pressed=None
                elif career and typ==native.BLUR:
                    pressed=None
                    view.desk.held=False
                    point=None
                    view.desk.hot=None
                    dirty=True
                elif typ==native.REFRESH:
                    dirty=True
                if cmd:
                    pressed=None
                    if cmd[0]=='quit' and view.can_exit():return
                    if cmd[0]=='full':
                        fullscreen=not fullscreen
                        check(full(win,fullscreen if new else (4097 if fullscreen else 0)))
                    else:view.action(*cmd)
                    dirty=True
                    if hasattr(view,'keyboard'):break
                if not native.read(event,0):break
    finally:
        if career:cursors.close()
        native.close(screen)
        fn('DestroyRenderer',None,P)(renderer)
        fn('DestroyWindow',None,P)(win)
        fn('Quit',None)()
