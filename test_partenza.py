from career import Career
from pathlib import Path
import tempfile,sys,partenza,production
from itertools import combinations
with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2;a.start()
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n)
        a.action(cmd,n)
    def resume():
        a.refresh();a.start(0)
    a.action('factory',0);click('department',1)
    click('quantity',1);click('quantity',1);click('order');click('order_yes')
    click('office');click('room',2)
    assert a.screen=='rampa'
    click('load_page')
    assert partenza.ready(a)
    for _ in range(2):click('advance_load')
    assert a.screen=='carico' and not partenza.ready(a)
    assert partenza.volume(a)==1570 and partenza.capacity(a)==6000
    assert production.stock(a)[0]==0 and not production.fit(a,0,1)
    click('stars',5);click('bulk',1)
    assert production.stock(a)[0]==2
    click('stars',1);click('bulk')
    assert len(a.cargo['parts'])==2
    click('move',2)
    assert production.stock(a)[0]==1
    click('load_page',2)
    click('car',0);click('car',1)
    assert partenza.ready(a)
    click('car',1)
    assert partenza.seats(a)==[2,1] and not partenza.ready(a)
    click('return');click('load_page',1)
    click('tyre',2);click('tyre',1)
    assert partenza.ready(a) and not a.cargo['tyres'][0][0]
    click('tyre',3);click('tyre',8)
    assert partenza.ready(a)
    click('tyre',9)
    assert not partenza.ready(a)
    resume()
    click('room',2)
    if len(sys.argv)>3:a.render(1280,720).save(sys.argv[3])
    click('load_page')
    assert a.cargo['parts']==[1] and not a.cargo['cars'][0]
    for w in (1280,1920,2560,3840):
        im=a.render(w,w*9//16)
        for (x,y,u,b,_),(X,Y,U,B,_) in combinations(a.buttons,2):
            assert u<=X or U<=x or b<=Y or B<=y
        if w==1280 and len(sys.argv)>2:im.save(sys.argv[2])
    click('depart');assert a.screen=='viaggio'
    resume();assert a.screen=='ufficio_gp'
    click('boxes');click('service_gp');click('swap',1)
    assert a.fitted[2][0]==1 and not a.cargo['parts']
    click('return_gp')
    for i in range(6):
        if i:click('calendar')
        click('gp_run',i)
    assert not a.cargo and a.weekends['0']['transport']['cars']==[False,True,True]
    resume();assert a.fitted[2][0]==1 and production.stock(a)[0]==1
    a.start();a.engineers.heads[4]=None
    a.action('tick',0);a.action('tick',0);a.action('room',2)
    assert not any(a.cargo['cars']) and partenza.ready(a)
    a.action('load_page',2)
    for i in [0,1]:a.action('car',i)
    a.action('return',0);a.action('load_page',1)
    for j in [0,1]:
        for _ in range(10):a.action('tyre',j*10+1)
        a.action('tyre',j*10+9)
    assert not partenza.ready(a)
    for _ in range(200):a.action('tyre',9)
    assert 0<=partenza.capacity(a)-partenza.volume(a)<30
print('Partenza, trasporto, gomme, box, muletto, ripresa e rientro OK')
