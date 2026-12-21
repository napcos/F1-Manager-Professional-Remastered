import sys,tempfile
from pathlib import Path
from career import Career
import balance,merchandising,risultati,weekend

with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    a.seed=42

    def click(cmd,n=0):
        a.render(1280,720)
        l,t,r,b,_=next(row for row in a.buttons if row[-1]==(cmd,n))
        assert [op for x,y,z,q,op in a.buttons if x<=(l+r)/2<z and y<=(t+b)/2<q]==[(cmd,n)]
        a.action(cmd,n)

    def reload():
        a.refresh()
        a.start(0)
        left,right=balance.accounts(a)
        assert sum(r[2] for r in left)==sum(r[2] for r in right)
        costs,revenue,fees=a.cash.shop.totals()
        assert (left[1][2],right[1][2])==(revenue,costs)
        assert right[3][2]==a.cash.running_cost()+fees
        return a.cash.shop

    initial=a.cash.balance
    click('phone')
    click('shop')
    shop=a.cash.shop
    assert len(shop.catalog)==21 and shop.catalog[6]==('T-shirt',1,5,10,100,4)
    for i,(_,_,base,price,lot,_) in enumerate(shop.catalog):
        quote=shop.quote(a,i,base,price,1)
        assert quote[2:]==(lot,lot*base)
        assert shop.quote(a,i,base,price*20,1)[1]==0
    click('shop_turn',1)
    click('shop_select',1)
    click('shop_lots',1)
    click('shop_material',1)
    click('shop_price',1)
    assert shop.draft==[4,12,2]
    click('shop_buy')
    a.action('shop_buy',0)
    assert a.cash.balance==initial-10000 and shop.totals()==(8000,0,2000)
    click('shop_select',1)
    assert shop.quote(a,1,4,12,2)[1]<shop.orders[0][5]
    a.action('shop_lots',10000)
    a.action('shop_buy',0)
    assert len(shop.orders)==1
    click('shop_select',1)
    a.action('shop_lots',19)
    click('shop_buy')
    a.render(1920,1080)
    shop=reload()
    assert a.cash.balance==initial-72000 and len(shop.orders)==2
    a.season.today=a.season.dates[-1]
    a.cash.settle(a)
    w=weekend.prepare(a,16)
    ids=[r[1] for r in w['rows']]
    qual=[[k,85000,1] for k in ids]
    race=[[k,1000,1,1,1,1,0] for k in ids]
    w.update(sessions=[qual,qual,race],retired={})
    a.weekends['16']=w
    risultati.finish(a,16)
    assert shop.stock(shop.orders[0])==0 and 0<shop.stock(shop.orders[1])<20000
    remaining=shop.stock(shop.orders[1])
    income=2000*12+(20000-remaining)*10
    assert shop.totals()==(68000,income,4000)
    a.store()
    shop=reload()
    risultati.finish(a,16)
    assert shop.totals()==(68000,income,4000)
    a.season.today=a.season.end
    a.cash.settle(a)
    assert a.cash.net_row(12)[-1]==a.cash.balance
    closing=a.cash.balance
    a.screen='calendar'
    a.action('new_year',1997)
    shop=reload()
    assert shop.totals()==(0,0,0) and a.cash.balance==closing-a.history[-1]['fee']
    assert len(shop.orders)==1 and shop.stock(shop.orders[0])==remaining
    bad=shop.orders[0].copy()
    bad[6]=20001
    try:merchandising.Shop(a,[bad])
    except ValueError:pass
    else:raise AssertionError('Giacenza negativa')
    print('Catalogo, ordini, saturazione, GP, bilancio e riporto delle scorte OK')
