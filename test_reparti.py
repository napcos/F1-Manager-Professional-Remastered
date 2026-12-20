from pathlib import Path
import tempfile,sys
import native
from career import Career

# Due risultati di fondo classifica. Il livello di riferimento vale 1.
levels=[1]*13
heads=[5,1, 5,4, 2,1, 1,3, 0,0]
values=[50,50,30]*5
new=native.departments(values,42,[19,0,20,0],levels,heads)
assert new[2::3]==[35,33,30,25,20]
assert values==[50,50,30]*5
low=native.departments([50,80,0]*5,42,[1,0,2,0],levels,heads)
high=native.departments([50,20,57]*5,42,[1,0,2,0],levels,heads)
assert 83<=low[1]<=86 and 53<=low[0]<=56
assert high[2]==57 and 14<=high[1]<=17 and 44<=high[0]<=47
out=native.departments(values,42,[19,1,20,1],levels,heads)
assert all(34<=m<=42 for m in out[::3])
try:native.departments([90,80,58]*5)
except ValueError:pass
else:raise AssertionError('Pressione fuori scala')
with tempfile.TemporaryDirectory() as t:
    a=Career(Path(sys.argv[1]),Path(t))
    a.team=2
    a.start()
    assert a.morale[:3]==[95,80,27]
    a.action('staff',0)
    for cmd in ('crew_morale','crew_cancel'):
        a.render(1280,720)
        assert any(z[-1]==(cmd,0) for z in a.buttons)
        a.action(cmd,0)
    assert a.crew_edit is None
    print('Motivazione, pressione, soddisfazione e schermata personale OK')
