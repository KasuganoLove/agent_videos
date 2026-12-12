from pathlib import Path
import sys,subprocess,os,re
from time import perf_counter as clock
root=Path(__file__).resolve().parents[3]/'codex_tmp'/'live63'
exe=root/'native'/'画中游.exe'
if '--publish' in sys.argv:exe=root.parents[1]/'tide-road'/'实时版'/'画中游-原画放映.exe'
mode='--compare' if '--all' in sys.argv else '--test'
log=root/'bench-stream.log'
created=log.stat().st_mtime_ns if log.exists() else 0
start=clock()
child=subprocess.Popen([str(exe),mode,str(root)],cwd=root/'tmp',creationflags=subprocess.CREATE_NO_WINDOW)
cursor=0
prev=n=total=ts=0
wait=5.;target=0.;samples=0
while True:
    try:rc=child.wait(timeout=wait)
    except subprocess.TimeoutExpired:rc=None
    if log.exists() and log.stat().st_mtime_ns!=created:
        with log.open('rb') as f:
            f.seek(cursor)
            read=f.read()
            cursor=f.tell()
        lines=read.decode('utf8',errors='replace')
        rest=[l for l in lines.splitlines() if ' frames | ' not in l]
        if rest:print('\n'.join(rest),flush=True)
        data=re.findall(r'(\d+)/(\d+) frames \| ([\d.]+) s',lines)
        if data:
            a,b,c=data[-1]
            if total!=int(b):
                prev=n=ts=0
                samples=0
            total=int(b);prev=n;n=int(a)
            last=ts;ts=float(c)
            rate=.3*n/max(.00001,ts)+.7*(n-prev)/max(.00001,ts-last)
            if total==25 and mode=='--compare':
                print('Loading',n,'of 25 scenes',flush=True)
            else:
                print(f'{n}/{total} frames | {ts:.3f} s | {rate:.3f} fps | next estimate {round((total-n)/rate,1)} s to end',flush=True)
            if n==total:wait=3.
            elif samples<2:
                samples+=1;wait=min(7.,max(2.,.16*total/rate));target=n+.20*total
            elif n<target-.035*total:
                samples=1;wait=max(4.,min(17.,.016*total/rate))
            else:
                target=min(total,n+.20*total);wait=max(1.,(target-n)/rate)
        elif ts and n<total:
            wait=4.;samples=1
    if rc is not None:
        print('Returned',rc,'elapsed',round(clock()-start,3),flush=True)
        sys.exit(rc)
