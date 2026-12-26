"""Lettura dei dati preparati oppure accesso diretto per gli strumenti di sviluppo."""
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parent
OPTIONS=('index','roster','offices','economy','finance','technical','laps','cargo','climate','calendar')

def read_data(iso,key):
    if iso is None:
        return (ROOT/'data'/key).read_bytes()
    args=[ROOT/'f1man',iso]
    if key!='index':
        args.append('--'+key)
    return subprocess.check_output(args,stderr=subprocess.DEVNULL)
