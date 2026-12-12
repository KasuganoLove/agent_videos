"""Author an offline stand-alone scene, with all assets local to the HTML body."""
from pathlib import Path
from layout import *
from encode import WEB
import base64
HERE=Path(__file__).resolve().parent
TEST=OUT/'preview.html'
FINAL=RELEASE/'归潮公路·画中游-实时.html'
def build(test=True,ms=4):
    items=json.loads((WEB/'manifest.json').read_text())
    template=(HERE/('test.html' if test else 'viewer.html')).read_text(encoding='utf8')
    assert template.startswith('<!doctype html>') and '<video' not in template
    if not test:
        import gzip
        raw=(TEMP/'mix'/'score.m4a').read_bytes()
        packed=gzip.compress(raw,compresslevel=2,mtime=0)
        (WEB/'score.m4a.gz').write_bytes(packed)
        items.append(['score.m4a',len(raw),len(packed)])
        template=template.replace('@@LINEART@@',(HERE.parent/'成片'/'画中游-骑行图.svg').read_text(encoding='utf8'))
        template=template.replace('/* LIVE STYLE */',(HERE/'stage.css').read_text(encoding='utf8'))
    code='const PARTS='+json.dumps(chapters(),ensure_ascii=False)+';\n'
    code+='const PROGRAMS='+json.dumps(programs(),ensure_ascii=False)+';\n'
    code+='const [BLOCK,BOUNDS]='+ (WEB/'bounds.json').read_text(encoding='ascii')+';\n'
    code+='const COVER='+ (WEB/'cover.json').read_text(encoding='ascii')+';\n'
    code+='const TOTAL_BYTES='+str(sum(row[1] for row in items))+', GL_SAMPLES='+str(ms)+';\n'
    for file in ['gpu.js','orbit.js','player.js','controls.js','loader.js']:
        if file in ('player.js','controls.js') and test:continue
        if file=='orbit.js' and not (HERE/file).exists():continue
        code+=(HERE/file).read_text(encoding='utf8')+'\n'
    template=template.replace('/* SCRIPT */',code)
    top,tail=template.split('<!-- DATA -->')
    dest=TEST if test else (OUT/'alternate.html' if '--trial' in sys.argv else FINAL)
    start=perf_counter()
    with dest.open('wb') as f:
        f.write(top.encode('utf8'))
        for k,(name,size,bytes_) in enumerate(items):
            with (WEB/(name+'.gz')).open('rb') as src:
                while True:
                    blob=src.read(1536*1024)
                    if not blob:break
                    f.write(b'<script type="application/x-tide">')
                    f.write(base64.b64encode(blob))
                    f.write(b'</script><script>readPart()</script>\n')
            entry=f'<script>take("{name}",{size},{bytes_},{str(k==len(items)-1).lower()})</script>\n'
            f.write(entry.encode('utf8'))
        f.write(tail.encode('utf8'))
    print(dest.name,dest.stat().st_size,round(perf_counter()-start,2),'s')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--test',action='store_true');p.add_argument('--msaa',type=int,default=4);p.add_argument('--trial',action='store_true')
    a=p.parse_args()
    build(a.test,a.msaa)
