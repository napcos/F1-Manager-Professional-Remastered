from career import Career
from pathlib import Path
import tempfile,sys,os
from window import run
iso=Path(sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    v=Career(iso,root)
    v.desk.shortcuts=True
    assert (len(v.pairs),len(v.free),len(v.drivers))==(19,21,59)
    v.render(1280,720)
    assert not any(b[-1][0] in ('continue','load') for b in v.buttons)
    v.action('new',0)
    for k in range(4):
        v.render(1280,720)
        l,t,r,b,_=next(item for item in v.buttons if item[-1]==('level',k))
        v.hover((l+r)/2,(t+b)/2)
        assert v.keyboard(40)==('level',k)
        v.action(*v.keyboard(40))
        v.render(1280,720)
        assert [op[1] for *_,op in v.buttons if op[0]=='choose']==list(v.pools[k])
        v.back()
    v.back()
    assert v.screen=='home' and v.keyboard(40)==('new',0)
    for team in range(19):
        v.action('new',0)
        v.action('level',3)
        v.action('choose',team)
        v.action('start',0)
        assert v.pair==v.pairs[team] and len(v.candidates())==21
        v.action('home',0)
    assert len(v.saves)==19
    def click(cmd,n=0):
        v.render(1280,720)
        l,t,r,b,_=next(item for item in v.buttons if item[-1]==(cmd,n))
        x,y=(l+r)/2,(t+b)/2
        hits=[op for a,b,c,d,op in v.buttons if a<=x<c and b<=y<d]
        assert hits==[(cmd,n)],hits
        v.action(*hits[0])
    click('new');click('level',0);click('choose',2);click('start')
    assert v.team==2 and v.pair==[4,5]
    click('manage');click('swap')
    assert v.pair==[5,4]
    click('pick',1)
    i=v.candidates()[0]
    v.action('replace',5)
    assert v.pair==[5,4]
    click('inspect',i);click('replace',i)
    assert v.pair==[5,i] and 4 in v.candidates()
    click('profile',1)
    v.action('text','Prova è riuscita')
    click('save');click('return');click('office');click('home')
    click('new');click('level',0);click('choose',2);click('start')
    assert not v.data and v.pair==[4,5]
    click('home');click('load');click('page_saves',1);click('page_saves',0)
    click('continue',1)
    assert v.pair==[5,i]
    click('home')
    v=Career(iso,root)
    v.desk.shortcuts=True
    click('continue');click('manage');click('profile',1)
    assert v.body=='Prova è riuscita'
    click('return');click('office');click('home')
    for w,h in [(1280,800),(1920,1080),(3440,1440),(3840,2160)]:
        for page in ['home','difficulty','teams','drivers','replace','load']:
            v.screen=page
            v.render(w,h)
            for x,y,r,b,op in v.buttons:
                assert 0<=x<r<=w and 0<=y<b<=h,op
    os.environ.update(SDL_VIDEODRIVER='dummy',SDL_VIDEO_DRIVER='dummy',F1MAN_RENDERER='software')
    v.screen='home'
    run(v,1280,720,once=True)
    print('Carriere OK')
