from pathlib import Path
import tempfile,sys
from career import Career
import balance,cash,forniture as f,native,production

with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()

    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),(a.screen,cmd,n)
        a.action(cmd,n)

    def reload():
        a.refresh()
        a.start(0)
        left,right=balance.accounts(a)
        assert sum(r[2] for r in left)==sum(r[2] for r in right)
        return {r[1]:r[2] for r in right}

    assert native.factory_cost(50000,3,4,100,55000,0)==(150000,30000,120000,55000,245000,1)
    assert native.factory_cost(50000,3,4,20,-1,-850000)[3:]==(24000,276000,1)
    assert not native.factory_cost(50000,3,4,0,0,-850001)[5]
    a.part=7
    a.material=5
    a.resources=74
    a.production[7]=3
    assert production.quote(a)==(371000,8,3)
    f.select(a,84)
    click('years',1)
    click('slot',6)
    click('bid')
    click('seal')
    assert a.deals['12'][:3]==[84,1,2]
    assert production.quote(a)==(371000,8,4)
    click('sponsors')
    a.action('office',0)
    a.action('factory',0)
    click('department',1)
    click('part',7)
    before=a.cash.balance
    click('order')
    click('dismiss')
    assert a.cash.balance==before and not a.cash.supplies
    click('order')
    from unittest.mock import patch
    with patch.object(a,'store',side_effect=OSError('Disco pieno')):
        try:click('order_yes')
        except OSError:pass
        else:raise AssertionError('Errore di salvataggio atteso')
    assert a.cash.balance==before and not a.orders and not a.cash.supplies and a.production[7]==3
    click('order_yes')
    assert a.cash.balance==before-1143000 and f.coverage(a,12)==(100,3880000)
    ledger=reload()
    assert ledger['Materiali']==0 and ledger['Gestione']==36000 and ledger['Parti vettura']==1113000
    assert a.cash.balance==before-1143000 and a.specs[0][2]==4
    invalid=a.cash.snapshot().copy()
    invalid['supplies']=a.cash.supplies*2
    try:cash.Cash(a,invalid)
    except ValueError:pass
    else:raise AssertionError('Movimento duplicato')
    a.season.today=a.season.end
    a.cash.settle(a)
    assert a.cash.net_row(12)[-1]==a.cash.balance and production.stock(a)[7]==3
    closing=a.cash.balance
    a.screen='calendar'
    a.action('new_year',1997)
    reload()
    assert a.cash.balance==closing-a.history[-1]['fee']
    assert f.coverage(a,12)==(100,3880000) and not a.cash.supplies
    a.part=7
    a.production[7]=3
    assert production.reason(a)=='Fondi insufficienti'
    # Scenario di prova con cassa positiva e credito sufficiente per un pezzo e mezzo.
    a.history[-1]['balance']=a.cash.initial=5000000
    a.supply_start['12']=3940000
    price,days,quality=production.quote(a)
    before=a.cash.balance
    production.action(a,'order')
    production.action(a,'order_yes')
    ledger=reload()
    assert ledger['Materiali']==quality*30000-60000 and ledger['Gestione']==30000
    assert a.cash.balance==before-price*3-30000-ledger['Materiali'] and f.coverage(a,12)==(100,0)
    assert a.specs[0][2]==4
    print('Qualità fornitore, costi, credito parziale, annullamento e riporto OK')
