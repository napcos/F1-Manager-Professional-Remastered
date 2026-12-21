from pathlib import Path
import tempfile,sys
from career import Career
import balance,forniture as f,native,risultati,weekend

with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    def click(cmd,n=0):
        a.render(1280,720)
        l,t,r,b,_=next(row for row in a.buttons if row[-1]==(cmd,n))
        assert [op for x,y,z,q,op in a.buttons if x<=(l+r)/2<z and y<=(t+b)/2<q]==[(cmd,n)]
        a.action(cmd,n)
    def reload():
        before=a.cash.balance
        a.store()
        a.refresh()
        a.start(0)
        assert before==a.cash.balance
        assert len(set(e.key for e in a.mail.items))==len(a.mail.items)
        left,right=balance.accounts(a)
        assert sum(r[2] for r in left)==sum(r[2] for r in right)
    def finish(gp,retire):
        a.season.today=a.season.dates[gp]
        a.cash.settle(a)
        w=weekend.prepare(a,gp)
        ids=[r[1] for r in w['rows']]
        qual=[[k,85000,1] for k in ids]
        race=[[k,1000,1,1,1,1,0] for k in ids]
        w.update(sessions=[qual,qual,race],retired={str(i):2000 for i in retire})
        a.weekends[str(gp)]=w
        risultati.finish(a,gp)
        reload()
        risultati.finish(a,gp)

    assert [native.promise_interest(3,5,2,n) for n in (4,5,6,13,14)]==[5,5,4,4,3]
    assert not native.promise_interest(5,5,1,3)
    assert not native.promise_interest(5,5,18,80)
    assert native.promise_interest(5,5,17,272)==4
    a.team=7
    a.start()
    f.select(a,56)
    assert f.info(a)[1]==5
    click('promise_open')
    click('promise_points',1)
    click('promise_cancel')
    assert not a.promise and f.info(a)[1]==5
    click('promise_open')
    for _ in range(7):click('promise_points',1)
    click('promise_apply')
    assert f.info(a)[1]==4 and not a.promises
    click('seal')
    assert a.promises['6'][1:3]==[1,11]
    reload()
    assert a.deals['6'][1]==4

    a.team=2
    a.start()
    assert not a.promises
    for i,slot in ((56,6),(27,7)):
        f.select(a,i)
        click('years',1)
        click('slot',slot)
        click('bid')
        assert a.answer=='Accettata'
        click('promise_open')
        click('promise_races',1)
        a.action('promise_points',100 if i==56 else 16-a.promise_edit[1])
        click('promise_apply')
        assert not a.answer
        a.action('seal',0)
        assert str(a.finance.partners[i][0]) not in a.deals
        click('bid')
        click('seal')
    a.spare_engines=[[9,-1,0],[1,-1,0]]
    reload()
    assert f.occupied(a)=={6:56,7:27}
    finish(0,[])
    assert all(r[3:5]==[1,16] and not f.outcome(r) for r in a.promises.values())
    finish(1,a.pair)
    assert f.outcome(a.promises['11'])==1 and f.outcome(a.promises['6'])==-1
    assert f.occupied(a)=={7:27} and '6' not in a.deals and not a.cover
    assert a.spare_engines==[[1,-1,0]] and a.lap_data==a.base_laps
    assert sum(v for _,v in a.cash.fees)==12000
    assert [e.key for e in a.mail.inbox(a.season.today) if e.key.startswith('promise-')]==['promise-6']
    a.season.today=a.season.end
    a.screen='calendar'
    a.action('new_year',1997)
    assert not a.promises and '11' in a.deals and '6' not in a.deals
    assert a.history[-1]['promises']['6'][4]==16
    print('Promesse, interesse, doppietta, ritiri, risoluzione e conferma OK')
