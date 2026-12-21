from datetime import date
from pathlib import Path
import json,sys,tempfile
import balance,native,production,prove
from career import Career

with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    def reload():
        a.refresh()
        a.start(0)
    def advance(stamp):
        a.season.reset(stamp)
        a.cash.settle(a)
        a.store()
        reload()
    base=1165000//12
    assert a.cash.management(1)==base and not a.cash.running_cost()
    advance('1997-01-31')
    assert a.cash.running_cost()==base
    # Simula una chiusura della 0.3.47, prima dell'introduzione della gestione.
    saved=json.loads(a.path.read_text())
    saved['version']='0.3.47'
    saved['cash'].pop('overhead_from')
    saved['cash']['rows'][0][-1]+=base
    a.path.write_text(json.dumps(saved))
    reload()
    jan=a.cash.balance
    assert not a.cash.running_cost() and a.cash.management(2)==base
    a.action('factory',0)
    a.action('department',7)
    a.action('site_kind',5)
    a.action('site_order',0)
    a.action('site_yes',0)
    assert a.cash.balance==jan-2000000
    charge=(1165000+105000+2000000)//12
    assert a.cash.management(2)==charge
    forecast=a.cash.commitments(a)[2][2]
    advance('1997-02-28')
    assert a.cash.balance==jan-2000000-charge-sum(a.cash.payments(a))
    assert a.cash.running_cost()==charge and a.cash.net_row(2)[-1]==a.cash.balance
    a.cash.settle(a)
    left,right=balance.accounts(a)
    assert right[2][2]==2000000 and right[3][2]==charge
    assert sum(x[2] for x in left)==sum(x[2] for x in right)
    a.screen='cash'
    for k in (102,103):
        a.account_line=k
        a.render(1280,720)
    advance('1997-12-31')
    assert a.cash.running_cost()==11*charge and a.cash.balance==forecast
    a.screen='calendar'
    a.action('new_year',1997)
    assert a.cash.management(1)==1270000//12 and not a.cash.running_cost()
    assert a.cash.spent==0
    # Stessi ingegneri, varia solo il rapporto fra organico e sedi attive.
    crew=[0,0,6,0,0]
    assert native.department_work(a.tables,2,5,1,crew)<native.department_work(a.tables,2,5,3,crew)
    assert native.department_work(a.tables,9,5,1,crew)==2
    assert native.department_work(a.tables,9,5,6,crew)==1
    assert native.drag_reduction(0,18,2)==20 and native.drag_reduction(0,19,2)==19
    assert production.design_days(a,0)>0
    print('Gestione, migrazione, cantieri, previsione e produttività OK')
