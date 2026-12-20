from career import Career
from pathlib import Path
import tempfile,sys,tecnica,json
from itertools import combinations
with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    tecnica.restore(a,{'seed':183})
    assert a.rules[0]==505 and a.rules[1][0]==[950,1440,270]
    initial=a.rivals
    def click(cmd,n=0):
        a.render(1280,720)
        assert any(z[-1]==(cmd,n) for z in a.buttons),cmd
        a.action(cmd,n)
    a.action('factory',0)
    click('department',5)
    click('part',0)
    click('department',1)
    click('quantity',1)
    click('order')
    click('order_yes')
    click('office')
    a.action('tick',2)
    assert a.cycles==1 and initial[2]==a.rivals[2] and initial[0]!=a.rivals[0]
    a.action('factory',0)
    click('department',4)
    click('mount',1)
    click('department',0)
    click('department',5)
    assert tecnica.mounted(a,0)=='Solo 97'
    click('adapt')
    assert a.dimensions[0]==[950,1325,246] and a.lots[0]==[950,1440,270]
    for w in (1280,1920,2560,3840):
        im=a.render(w,w*9//16)
        for (x,y,r,b,_),(X,Y,R,B,_) in combinations(a.buttons,2):
            assert r<=X or R<=x or b<=Y or B<=y
        if w==1280 and len(sys.argv)>2:im.resize((864,486)).save(sys.argv[2])
    expected=a.rivals
    a.refresh()
    a.start(0)
    assert a.rivals==expected and a.dimensions[0]==[950,1325,246]
    assert tecnica.mounted(a,0)=='Solo 97'
    a.action('factory',0)
    click('department',1)
    click('quantity',1)
    click('order')
    click('order_yes')
    click('office')
    a.action('tick',2)
    a.action('factory',0)
    click('department',4)
    click('mount',2)
    assert tecnica.mounted(a,0)=='OK 97 + 98'
    data=json.loads(a.path.read_text())
    for k in ('seed','lots','dimensions'):data['manufacturing'].pop(k)
    a.path.write_text(json.dumps(data))
    a.refresh()
    a.start(0)
    assert tecnica.mounted(a,0)=='N/D'
print('Sviluppo IA, misure, montaggio, migrazione e ricarica OK')
