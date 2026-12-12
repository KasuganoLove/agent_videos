"""From the workspace root run: python tide-road/live/build.py web
The master MP4 is not an input. The preparation step only needs the models,
score, artwork and compiler. Caches and build products stay under the project.
"""
import os,sys,subprocess,shutil,argparse
from pathlib import Path
from time import perf_counter
HERE=Path(__file__).resolve().parent
WORK=HERE.parents[1]
SCRATCH=WORK/'codex_tmp'/'live63'
FILM=WORK/'codex_tmp'/'atlas63'
RELEASE=HERE.parent/'实时版'
ENV=dict(os.environ)
for folder in (SCRATCH/'tmp',RELEASE):folder.mkdir(exist_ok=True,parents=True)
ENV.update(PYTHONUTF8='1',PYTHONIOENCODING='utf8',PYTHONUNBUFFERED='1',PYTHONDONTWRITEBYTECODE='1',
           OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',TMP=str(SCRATCH/'tmp'),TEMP=str(SCRATCH/'tmp'),
           PYINSTALLER_CONFIG_DIR=str(SCRATCH/'pyconfig'))
PY=Path(sys.executable)
def run(file,*args):
    py=PY;env=ENV.copy()
    print('Running',Path(file).name,*args,flush=True)
    subprocess.run([str(py),str(HERE/file),*map(str,args)],cwd=WORK,env=env,check=True)
def prepare():
    full=FILM/'mix'
    if not (full/'tide.wav').exists():run('../produce.py','sound')
    if not (HERE.parent/'成片'/'归潮公路·画中游-海报.jpg').exists() or not (HERE.parent/'成片'/'画中游-骑行图.svg').exists():
        run('../produce.py','art')
    if not (full/'score.m4a').is_file():run('../music/album.py')
    if any(not (FILM/p).is_file() for p in ('silk-01.npy','plates.png','last-rock.png')):run('../film/mount.py')
    run('graphics.py')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('target',choices=['web','native','all','audit','reference'])
    p.add_argument('--workers',type=int,default=5)
    p.add_argument('--reuse',action='store_true',help='Reuse previously exported resources when relinking only')
    a=p.parse_args()
    start=perf_counter()
    if a.target=='reference':
        run('proof.py','raw');run('negative.py')
        return
    if a.target=='audit':
        run('audit.py','--profile');run('calibrate.py','rerun',3)
        return
    if not a.reuse:prepare()
    if a.target in ('all','web'):
        if not a.reuse:
            run('bake.py','--workers',a.workers,'--samples',3)
            run('clusters.py');run('encode.py');run('cover.py')
        run('web.py')
    if a.target in ('all','native'):
        if not a.reuse:
            for taps in (3,16):run('bake.py','--samples',taps,'--workers',1,'--eras',19,'--only-motion')
            run('trace_data.py')
        run('freeze.py')
        shutil.copy2(SCRATCH/'native'/'画中游.exe',RELEASE/'画中游-原画放映.exe')
        shutil.copy2(SCRATCH/'atlas'/'CREDITS.txt',RELEASE/'组件许可.txt')
    print('Ready',a.target,round(perf_counter()-start,1),'s',flush=True)
if __name__=='__main__':main()
