"""Compare native-resolution Rec.709 luma at 384,000 stratified locations per frame."""
from proof import CHECK,frames
from bake import *
def indices(k):
    y,x=np.ogrid[:400,:960]
    yy=4*y+((y*7+k)%4)
    xx=4*x+((y*673+x*313+k)%4)
    return yy,xx
def ref(name,fr,pts):
    y=np.memmap(CHECK/f'{name}-{fr}.p010',mode='r',dtype='<u2',shape=(1600,3840))
    return ((y[pts].astype(F)/64.)-64.)*(255./876.)
def candidate(name,fr,count):
    im=np.fromfile(OUT/name/f'{count}-{fr}.rgb',dtype='u1').reshape(400,960,3).astype(F)
    return im[:,:,0]*.2126+im[:,:,1]*.7152+im[:,:,2]*.0722
def numbers(raw,b):
    df=np.abs(raw-b)
    psnr=20*np.log10(255./max(float(np.sqrt(np.mean(df*df))),1e-6))
    return [round(float(v),3) for v in [psnr,df.mean(),np.mean(df>12.)*100.,np.mean(df>32.)*100.,np.mean(df*df)]]
def analyse(args):
    if not args:raise SystemExit('Expected a comparison folder and mode, e.g. webcheck:0 webcheck:16')
    use_print=all((CHECK/f'print-{f}.p010').is_file() for f in frames())
    keys=(['print'] if use_print else [])+args
    rows=[]
    for f in frames():
        if any(not (OUT/n.split(':')[0]/(n.split(':')[1]+f'-{f}.rgb')).is_file() for n in args):continue
        idx=indices(f)
        a=ref('raw',f,idx)
        r=[numbers(a,ref('print',f,idx))] if use_print else []
        for entry in args:
            name,k=entry.split(':')
            r.append(numbers(a,candidate(name,f,int(k))))
        rows.append((f,r))
    if not rows:raise SystemExit('No matching samples. Run proof.py raw and tests/compare.mjs first.')
    if '--details' in sys.argv:
        print('frame',*keys)
        for f,r in rows:print('%7.3f'%(f/60.),' '.join('%5.2f'%s[0] for s in r))
    tab=np.array([r for f,r in rows])
    print('Samples',len(rows),'× 384000 pixels')
    for j,k in enumerate(keys):
        col=tab[:,j,:];worst=np.argsort(col[:,0])[:4]
        print(k,'avgPSNR %.3f, combined %.3f dB, abs %.3f, >12 %.3f%% >32 %.3f%%'%
              (col[:,0].mean(),10*np.log10(255.*255./col[:,4].mean()),col[:,1].mean(),col[:,2].mean(),col[:,3].mean()),
              'worst',[(round(rows[i][0]/60.,3),float(col[i,0])) for i in worst])
    (OUT/('compare-'+args[-1].split(':')[0]+'.json')).write_text(json.dumps(dict(keys=keys,rows=rows)),encoding='utf8')
if __name__=='__main__':
    analyse([k for k in sys.argv[1:] if ':' in k])
