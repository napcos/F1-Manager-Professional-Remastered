from pathlib import Path
import tempfile,sys
from career import Career

with tempfile.TemporaryDirectory() as t:
    game=Career(Path(sys.argv[1]),Path(t))
    game.team=2
    game.start()
    desk=game.desk
    assert not desk.shortcuts
    for original in (False,True):
        assert game.original==original
        for room in (0,1):
            game.room=room
            for size in [(800,600),(1440,810),(1920,1080),(2560,1440),(3840,2160),(1920,800)]:
                game.render(*size)
                assert len(desk.spots)==8+room
                if not original and size[0]*9==size[1]*16:
                    _,_,left,top,(width,height)=game.cache
                    assert left==top==0 and width==size[0]
                    assert abs(height-width*game.rooms[room].height/game.rooms[room].width)<=0.5
                for l,t,r,b,label,op in desk.spots:
                    x,y=(l+r)//2,(t+b)//2
                    game.hover(x,y)
                    assert desk.hot[4:]==(label,op), (room,size,label)
                    assert next(k for a,c,e,f,k in reversed(game.buttons) if a<=x<e and c<=y<f)==op
                game.action('help_object','Bilancio')
                game.render(*size)
                assert desk.dialog=='Bilancio'
                game.back()
                game.action('phone',0)
                game.render(*size)
                assert {op for *_,op in game.buttons}=={('bank',0),('sponsors',0),('close_dialog',0)}
                game.back()
        game.action('toggle_art',0)
    assert game.keyboard(67)==('shortcuts',0)
print('Uffici e zone interattive OK')
