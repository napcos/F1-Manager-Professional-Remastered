"""Collaudo, preventivo, registrazioni contabili e condizione motore."""
from pathlib import Path
from unittest.mock import patch
import tempfile,sys
import balance,cash,forniture,native,prove,sinistri
from career import Career

with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    a.deals={'11':[27,2,2,[7],'1997-01-01'],'2':[1,3,1,[],'1997-01-01']}
    a.store()
    a.refresh()
    a.start(0)
    for cmd,n in [('factory',0),('department',1),('part',0),('quantity',1),
                  ('order',0),('order_yes',0),('office',0),('tick',2),('factory',0),
                  ('department',4),('mount',1),('department',3),('department',6)]:
        a.action(cmd,n)
    a.test_gp=16
    day=a.season.today
    before=a.cash.balance
    assert native.private_run(5000,8000,99)==(8000,600,100)
    engine,usage,items=prove.quote(a)
    assert items==[(11,8000,4000),(2,600,480)] and 0<usage<100
    a.action('test_run',0)
    assert a.test_result and not a.usage and a.cash.balance==before
    with patch.object(a.mail,'pending',return_value=True),patch.object(a.mail,'open'):
        a.action('test_day',0)
    assert not a.research and not a.usage and a.cash.balance==before and day==a.season.today
    a.usage[engine]=99
    a.action('test_day',0)
    assert a.usage=={engine:100} and sinistri.faults(a,0)==[9]
    assert a.cash.supplies[-2:]==[[day.isoformat(),g,v,p,-18] for g,v,p in items]
    assert forniture.used(a,11)==8000 and forniture.used(a,2)==600
    a.action('test_day',0)
    assert a.cash.supplies_paid(11)==4000 and a.cash.supplies_paid(2)==480
    saved=a.cash.balance
    a.refresh()
    a.start(0)
    assert a.cash.balance==saved and sinistri.condition(a,engine)==0
    right=balance.accounts(a)[1]
    assert {label:v for _,label,v,_ in right if label in ('Gomme','Carburante')}=={'Gomme':4000,'Carburante':480}
    rows=a.cash.supplies
    for bad in [rows[:-1],rows+rows[-2:],rows[:-1]+[[day.isoformat(),2,600,480,-3]],
                rows[:-1]+[[day.isoformat(),2,601,480,-18]]]:
        try:cash.Cash(a,{'supplies':bad})
        except ValueError as ex:assert 'collaudo' in str(ex).lower()
        else:raise AssertionError(bad)
    sinistri.repair(a,engine,9)
    assert sinistri.condition(a,engine)==100
    print('Preventivo, sconti, usura, blocchi, riparazione e bilancio OK')
