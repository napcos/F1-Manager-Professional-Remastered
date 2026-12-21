from pathlib import Path
import json,struct,sys,tempfile
import native,prove,weekend
from career import Career

with tempfile.TemporaryDirectory() as tmp:
    a=Career(Path(sys.argv[1]),Path(tmp))
    a.team=2
    a.start()
    data=a.lap_data
    stock=[0]*9
    assert len(a.rivals)==19
    assert a.rivals[2]==[514,58,40,0]
    assert a.rivals[18]==[535,60,55,0]
    for team,row in enumerate(a.rivals):
        profile=native.profile(row)
        assert profile[0]==struct.unpack_from('<I',data,len(data)-19*1212+team*1212+332)[0]
        driver=a.pair[0]
        kg=struct.unpack_from('<I',data,38404+568*driver+116)[0]
        for angle in (30,45):
            setup=[angle,angle,*prove.BASE[2:]]
            lap=native.laps(data,team,driver,0,setup,stock,profile)
            wind=native.tunnel(data,stock,angle,angle,profile)
            assert lap[4]==row[0]+kg and list(lap[1:3])==wind[:2]
            if angle==30:assert wind[:2]==row[1:3]
    def run(profile):
        return native.laps(data,a.team,a.pair[0],0,prove.BASE,stock,profile)
    ref=run([514000,58000,40000])
    for changed in ([530000,58000,40000],[514000,48000,40000],[514000,58000,50000]):
        assert run(changed)[0]!=ref[0]
    initial=a.rivals
    _,_,a.rivals=native.technical(a.tables,183,6,a.team,a.finance.levels)
    assert a.rivals[a.team]==initial[a.team]
    assert any(r[0]<init[0] for r,init in zip(a.rivals,initial))
    w=weekend.prepare(a,0)
    for row in w['rows']:
        assert row[19:]==native.profile(a.rivals[row[0]])
    def simulate(rows):
        return native.weekend(data,0,0,183,rows)
    w['sessions']=[simulate(w['rows'])]
    a.rivals=initial
    restored=weekend.restore(json.loads(json.dumps({'0':w})))['0']
    assert simulate(restored['rows'])==w['sessions'][0]
    legacy=[r[:19] for r in w['rows']]
    legacy[2][8:17]=[-3]*9
    old={'rows':legacy,'sessions':[simulate(legacy)]}
    assert weekend.restore({'0':old})['0']==old
    assert simulate(legacy)==simulate([r+[0]*3 for r in legacy])
    assert simulate(legacy)!=w['sessions'][0]
    w['rows'][0][19]=-1
    try:weekend.restore({'0':w})
    except ValueError:pass
    else:raise AssertionError('Massa non valida accettata')
    print('19 profili, massa, aerodinamica, sviluppo IA e compatibilità GP OK')
