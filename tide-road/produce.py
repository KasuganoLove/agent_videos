"""Windows production entry point for 归潮公路 · 画中游."""
import argparse
from pathlib import Path
import os
import shutil
import subprocess
import sys

SOURCE=Path(__file__).resolve().parent
ROOT=SOURCE.parent
TEMP=ROOT/'codex_tmp'/'atlas63'
OUTPUT=SOURCE/'成片'
ENV=os.environ.copy()
ENV.update(PYTHONIOENCODING='utf-8',PYTHONUNBUFFERED='1',PYTHONDONTWRITEBYTECODE='1',
           TEMP=str(TEMP/'tmp'),TMP=str(TEMP/'tmp'))
PYTHON=sys.executable
def run(file,*args):
    print('▶',file,*args,flush=True)
    subprocess.run([PYTHON,str(SOURCE/file),*map(str,args)],cwd=ROOT,env=ENV,check=True)

def produce(choice,software):
    (TEMP/'tmp').mkdir(parents=True,exist_ok=True)
    OUTPUT.mkdir(parents=True,exist_ok=True)
    if not all(shutil.which(a) for a in ('ffmpeg','ffprobe')):
        raise FileNotFoundError('ffmpeg and ffprobe must be on PATH.')
    if choice in ('all','sound'):
        run('music/instruments.py')
        run('music/tune.py')
        run('music/score.py')
        run('music/synth.py')
        run('music/foley.py')
        run('music/mix.py')
    if choice in ('all','art'):
        run('film/keyart.py')
        run('film/writing.py')
    if choice in ('all','proof','picture'):
        run('film/mount.py')
    if choice=='proof':
        run('film/movie.py','--title','--width','1440','--cell','480','--cols','3','--prefix','review',
           '--times',3.61,10.88,16.16,30.12,38.4,41.9,49.3,52.8,58.6,64.71,76.71,85.8,95.56,
           98.4,102.,109.73,117.3,137.9,144.17,149.8,162.13,169.44,172.78333,172.8,173.15,
           177.95,186.14,194.15,199.4,200.31,210.31,216.51,221.26,223.2,234.71,251.6,260.3,
           266.5,271.8,276.22,278.21,279.15)
    if choice=='motion':
        run('film/registration.py')
        run('film/contours.py')
        run('film/continuity.py','--fps','60')
        run('film/blocking.py','--rate','60','--label','blockFinal')
    if choice in ('all','picture'):
        run('film/reels.py',*(['--cpu'] if software else []))
    if choice in ('all','print'):
        run('film/release.py','master')
        run('film/stills.py')
        run('film/passage.py')
    if choice in ('all','room'):
        run('music/album.py')
        run('film/screening.py')
    if choice in ('all','check'):
        run('film/qc.py','master')
        run('film/cues.py','master')
    print('OK',choice,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=['all','sound','art','proof','motion','picture','print','room','check'])
    p.add_argument('--cpu',action='store_true',help='Compress with libx265. OpenGL 4.3 is still required for the scene.')
    opts=p.parse_args()
    produce(opts.stage,opts.cpu)
