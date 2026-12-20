import os, argparse, tempfile
from pathlib import Path
from career import Career, VERSION
from window import run

def main():
    parser=argparse.ArgumentParser(description='F1man '+VERSION)
    parser.add_argument('--size',default='1280x720')
    parser.add_argument('--test',action='store_true',help='Verifica avvio e carriera temporanea')
    args=parser.parse_args()
    w,h=map(int,args.size.split('x'))
    if args.test:
        os.environ['SDL_VIDEODRIVER']='dummy'
        os.environ['SDL_VIDEO_DRIVER']='dummy'
        os.environ['F1MAN_RENDERER']='software'
        with tempfile.TemporaryDirectory() as folder:
            app=Career(None,Path(folder))
            run(app,w,h,once=True)
            app.team=2
            app.start()
            for cmd in ('office','factory','office','staff','engineers'):
                app.action(cmd,-1 if cmd=='engineers' else 0)
                assert app.render(w,h).size==(w,h)
            assert len(app.engineers.people)==76 and len(app.teams)==19
            print('F1man',VERSION,'OK',w,h)
        return
    base=Path(os.getenv('XDG_DATA_HOME') or Path.home()/'.local/share')/'f1man'
    run(Career(None,base),w,h)
