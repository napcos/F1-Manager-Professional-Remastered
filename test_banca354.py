from pathlib import Path
import tempfile,sys
from balance import accounts
from cash import Cash
from career import Career
import native

with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()

    def click(cmd,n=0):
        a.render(1280,720)
        l,t,r,b,_=next(row for row in a.buttons if row[-1]==(cmd,n))
        assert [op for x,y,z,q,op in a.buttons if x<=(l+r)/2<z and y<=(t+b)/2<q]==[(cmd,n)]
        a.action(cmd,n)

    def reload():
        a.refresh()
        a.start(0)
        left,right=accounts(a)
        assert sum(r[2] for r in left)==sum(r[2] for r in right)
        assert left[0][2]==a.cash.initial+a.cash.credit() and right[0][2]==a.cash.paid()

    def close(stamp):
        a.season.reset(stamp)
        a.cash.settle(a)
        a.cash.settle(a)
        a.store()
        reload()

    initial=a.cash.balance
    click('phone')
    click('bank')
    a.action('bank_step',20000)
    assert not a.finance.offer(a)[2]
    a.action('bank_accept',0)
    assert a.cash.balance==initial and not a.cash.loans
    a.action('bank_step',-20000)
    click('bank_step',1000)
    assert a.finance.offer(a)[:3]==(7,89166,1)
    click('bank_accept')
    a.action('bank_accept',0)
    reload()
    assert a.cash.balance==initial+1000000 and len(a.cash.loans)==1
    close('1997-01-31')
    jan=a.cash.balance
    assert a.cash.paid()==89166 and jan==a.cash.net_row(1)[-1]
    a.action('bank',0)
    click('bank_step',100)
    click('bank_term',1)
    rate,payment,allowed,_,_=a.finance.offer(a)
    assert allowed and rate>7 and payment==native.bank_payment(100000,2,rate)
    click('bank_accept')
    reload()
    assert a.cash.balance==jan+100000 and a.cash.net_row(1)[-1]==jan
    assert [r[1] for r in a.cash.active_loans()]==[11,24]
    close('1997-12-31')
    assert a.cash.paid()==89166*12+payment*11
    assert a.cash.net_row(12)[-1]==a.cash.balance
    closing=a.cash.balance
    a.screen='calendar'
    a.action('new_year',1997)
    reload()
    assert a.cash.year==1998 and len(a.cash.loans)==1
    assert a.cash.balance==closing-a.history[-1]['fee'] and not a.cash.credit()
    close('1998-12-31')
    assert a.cash.paid()==12*payment and a.finance.offer(a)[-1]==payment
    a.screen='calendar'
    a.action('new_year',1998)
    close('1999-01-31')
    assert a.cash.paid()==payment and not list(a.cash.active_loans())
    assert not a.cash.bank_month(2)
    row=['1999-01-01',1000,1,7]
    for invalid in ([row]*26, [['2000-01-01',1000,1,7]], [row[:3]+[29]], [row[:2]+[0,7]]):
        try:Cash(a,loans=invalid)
        except ValueError:pass
        else:raise AssertionError(invalid)
    print('Banca, rifiuto, accrediti, rate, scadenze e due cambi di stagione OK')
