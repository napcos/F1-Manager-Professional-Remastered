from career import Career
from pathlib import Path
import tempfile,sys
with tempfile.TemporaryDirectory() as t:
    game=Career(Path(sys.argv[1]),Path(t))
    assert len(game.skin.faces)==59 and all(im.size==(75,75) for im in game.skin.faces)
    game.action('new',0)
    game.action('level',0)
    game.action('start',0)
    game.action("shortcuts",0)
    assert not game.original
    for w,h in [(1024,768),(1280,800),(1920,1080),(3440,1440),(3840,2160)]:
        def hit(op):
            x,y,r,b,_=next(row for row in game.buttons if row[-1]==op)
            hits=[c for a,l,d,q,c in game.buttons if a<=(x+r)/2<d and l<=(y+b)/2<q]
            assert hits==[op],hits
            game.action(*op)
        for i in range(2):
            game.render(w,h)
            hit(('toggle_art',0))
        assert not game.original
        game.render(w,h)
        hit(('factory',0))
        for i in range(5):
            game.render(w,h)
            hit(('department',i))
            assert game.department==i
        game.render(w,h)
        hit(('factory_note',0))
        assert game.editing and game.cat==2
        game.render(w,h)
        hit(('return',0))
        assert game.screen=='factory'
        game.render(w,h)
        hit(('office',0))
        assert game.screen=='office'
    print('Menu, uffici e fabbrica OK')
