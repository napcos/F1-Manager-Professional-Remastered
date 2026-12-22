from career import Career
from pathlib import Path
from itertools import combinations
import tempfile,sys,copy,treni,partenza,weekend

with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n)
        a.action(cmd,n)
    def resume():
        a.refresh();a.start(0)
    def begin():
        a.start();a.seed=1997
        a.action('tick',0);a.action('tick',0)
        a.action('room',2);a.action('load_page',0)
    begin()
    click('depart');click('arrive');click('tactic')
    rows=weekend.prepare(a,0)['rows']
    dry=weekend.forecast(a,None,0,rows)
    assert not any(wet for _,_,wet in weekend.team_status(rows,dry,0))
    # Una sola auto sul bagnato basta per la spia blu, anche dopo il rientro.
    rows[3][5]=5
    mixed=weekend.forecast(a,None,0,rows)
    assert mixed is not dry
    trace=[0]*882
    trace[748:750]=[100,200]
    trace[754:756]=[140,240]
    trace[878:880]=[140,200]
    for now,count in ((99,0),(100,1),(140,2),(200,1),(240,0)):
        status=weekend.team_status(rows,trace,now)
        assert status[1]==(rows[2][0],count,True)
        assert status[-1]==(rows[-1][0],int(140<=now<200),False)
    click('boxes');click('tyres')
    click('set',0);click('back_tyres')
    click('return_gp');click('gp_run',0)
    r=a.cargo['sets'][0]
    assert r['life'][0]<100 and r['life'][1:]==[100]*9
    click('tyres');click('set',1);click('back_tyres')
    for i in (1,2,3,4):click('calendar');click('gp_run',i)
    assert r['lock']==2 and r['life'][1]<100
    click('gp_view',3)
    if a.weekends['0']['rows'][0][17]==1:click('gp_stop',0)
    click('tyres')
    for slot,n in enumerate([3,6,4]):
        click('slot',slot);click('set',n-1)
    assert r['plan']==[3,6,4]
    a.action('set',6)
    assert r['plan']==[3,6,4]
    for width in (1280,1920,2560,3840):
        im=a.render(width,width*9//16)
        for (x,y,u,b,_),(X,Y,U,B,_) in combinations(a.buttons,2):
            assert u<=X or U<=x or b<=Y or B<=y
        assert not any(z[-1]==('set',6) for z in a.buttons)
        if width==1280 and len(sys.argv)>2:im.resize((864,486)).save(sys.argv[2])
    before=copy.deepcopy(a.cargo['sets'])
    resume()
    assert a.cargo['sets']==before
    invalid=copy.deepcopy(a.cargo)
    invalid['sets'][0]['plan'][1]=7
    try:treni.validate(invalid)
    except ValueError:pass
    else:raise AssertionError('Cambio mescola')
    # Con i profili 1997 la prima vettura si ritira prima della prima sosta.
    checkpoint=a.path.read_bytes()
    click('calendar');click('gp_run',5)
    resume()
    retired=a.weekends['0']
    hist=retired['tyre_history']['2'][0]
    assert retired['retired'][str(a.pair[0])]==3000
    assert next(row for row in retired['sessions'][2] if row[0]==a.pair[0])[3]==0
    assert [i+1 for i,(x,y) in enumerate(zip(hist['before'],hist['after'])) if y<x]==[3]
    # Riparti dalla stessa griglia con una sequenza che completa le due soste.
    a.path.write_bytes(checkpoint)
    resume()
    a.seed=2001
    click('calendar');click('gp_run',5)
    resume()
    w=a.weekends['0']
    hist=w['tyre_history']['2'][0]
    assert hist['plan']==[3,6,4]
    assert next(row for row in w['sessions'][2] if row[0]==a.pair[0])[3]==2
    print('Melbourne',hist)
    assert [i+1 for i,(x,y) in enumerate(zip(hist['before'],hist['after'])) if y<x]==[3,4,6]
    assert w['transport']['sets'][0]['life']==hist['after']
    begin()
    a.setups['0']=[30,30,9,5,100,1]
    a.action('load_page',1);a.action('tyre',9)
    click('depart');click('arrive');click('tactic')
    rows=weekend.prepare(a,0)['rows']
    trace=weekend.forecast(a,None,0,rows)
    assert all(wet for _,_,wet in weekend.team_status(rows,trace,0))
    click('live')
    assert trace[748:880]==a.samples[748:880]
    resume()
    assert a.screen=='monitor_gp' and trace[748:880]==a.samples[748:880]
    click('finish_live')
    for i in range(1,6):
        if i:a.action('calendar',0)
        a.action('gp_run',i)
    wet=a.weekends['0']['transport']['sets'][0]
    assert wet['wet']==1 and wet['life'][9]<100 and wet['life'][:9]==[100]*9
print('Gomme, blocco mescola, usura per matricola, pioggia e ripresa OK')
