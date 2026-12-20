from career import Career
from pathlib import Path
from itertools import combinations
import native,prove,tempfile,sys
with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),cmd
        a.action(cmd,n)
    a.action('factory',0)
    click('department',1)
    click('part',0)
    click('quantity',1)
    click('order')
    click('order_yes')
    click('office')
    a.action('tick',2)
    a.action('factory',0)
    click('department',4)
    click('mount',1)
    cash,day=a.cash.balance,a.season.today
    click('department',3)
    click('department',6)
    click('test_run')
    r,stock,prev=a.test_result
    print(a.pages[0][0],r,stock)
    assert r[0]!=stock[0] and prev is None
    click('test_setting',1)
    click('test_run')
    assert a.test_result[0][0]!=r[0] and a.test_result[2]==r[0]
    for w in (1280,1920,2560,3840):
        im=a.render(w,w*9//16)
        for (x,y,u,b,_),(X,Y,U,B,_) in combinations(a.buttons,2):
            assert u<=X or U<=x or b<=Y or B<=y
        if w==1280 and len(sys.argv)>2:im.resize((864,486)).save(sys.argv[2])
    click('test_car')
    assert prove.key(a) not in a.setups
    click('test_gp',1)
    click('test_setting',11)
    assert a.season.today==day and a.cash.balance==cash
    a.refresh()
    a.start(0)
    assert a.setups['0'][0]==35 and a.setups['3'][5]==1
    def lap(driver,tyre,wear=100,rain=0):
        return native.laps(a.lap_data,a.team,driver,0,[30,30,9,tyre,wear,rain],[0]*9)[0]
    times=[lap(a.pair[0],2),lap(a.pair[1],2),lap(a.pair[0],4),lap(a.pair[0],2,30),lap(a.pair[0],2,100,1),lap(a.pair[0],5,100,1)]
    print(times)
    assert len(set(times))==6 and times[-1]<times[-2]
    for i in range(17):
        for j in range(19):
            assert native.laps(a.lap_data,j,a.pairs[j][0],i,prove.BASE,[0]*9)[0]>0
print('Prove, piloti, gomme, componenti, 323 combinazioni e salvataggio OK')
