"""Prepare the subset of the CC0 VSCO 2 Community Edition used in this score."""
import concurrent.futures as pool
import hashlib
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
CACHE=ROOT/'codex_tmp'/'atlas63'
BANK=CACHE/'orchestra'
PIN='440300901dfe9275fd84e0b7763af1f8443ae62e'
URL='https://raw.githubusercontent.com/sgossner/VSCO-2-CE/'+PIN+'/'
INDEX=CACHE/'instruments.json'

sources={
    'horn':'Brass/F Horn/sus',
    'horns':'Brass/F Horn/stac',
    'bones':'Brass/Tenor Trombone/sus',
    'trumpet':'Brass/Trumpet/sus',
    'tuba':'Brass/Tuba/sus',
    'oboe':'Woodwinds/Oboe/Sus',
    'flute':'Woodwinds/Flute/susvib',
    'reed':'Woodwinds/Clarinet/susLong',
    'vln':'Strings/Violin Section/susVib',
    'solo':'Strings/Solo Violin/Arco Vib',
    'trem':'Strings/Violin Section/Trem',
    'vla':'Strings/Viola Section/susvib',
    'vc':'Strings/Cello Section/susvib',
    'bass':'Strings/Solo Contrabass/SusVib',
    'bow':'Strings/Violin Section/Spic',
    'chop':'Strings/Cello Section/spic',
    'pizz':'Strings/Cello Section/pizzT',
    'harp':'Strings/Harp',
    'piano':'Keys/Upright Nr1',
    'glock':'Percussion/Glock',
    'timps':'Percussion/Timpani'
}

def velocity(name):
    m=re.search(r'_[vV](\d)',name)
    if m:return int(m[1])
    if '_pp' in name:return 1
    if '_p.' in name:return 1
    if '_mf' in name:return 2
    if '_f' in name:return 3
    return 2

def catalogue():
    """Use the exact choices made when scoring the film, including their order."""
    spec=json.loads(Path(__file__).with_name('vsco-selection.json').read_text(encoding='utf8'))
    if spec['commit']!=PIN:raise ValueError('VSCO manifest has a different source revision')
    for tag,note,item in spec['notes']:
        if not re.fullmatch(r'[a-z0-9]+',tag) or not re.fullmatch(r'[A-Za-z0-9#-]+',note):
            raise ValueError('Invalid sample filename')
        if item['path'].startswith('/') or '..' in item['path'].split('/') or not item['path'].lower().endswith('.wav'):
            raise ValueError('Invalid sample path')
    return spec['notes']

def select_from_upstream():
    """Reproduce the selection rules, only needed when updating the manifest."""
    if not INDEX.is_file():
        CACHE.mkdir(exist_ok=True,parents=True)
        src='https://api.github.com/repos/sgossner/VSCO-2-CE/git/trees/'+PIN+'?recursive=1'
        INDEX.write_bytes(urllib.request.urlopen(src,timeout=30).read())
    tree=json.loads(INDEX.read_text(encoding='utf-8'))
    assert tree['sha']==PIN
    wavs=[entry for entry in tree['tree'] if entry['path'].lower().endswith('.wav')]
    chosen=[]
    for voice,folder in sources.items():
        groups={}
        for item in wavs:
            prefix,name=item['path'].rsplit('/',1)
            if prefix!=folder:continue
            match=re.search(r'(?:^|_)([A-G][#b]?-?\d)(?:_|\.)',name)
            note=match[1] if match else name.split('_')[0]
            groups.setdefault(note,[]).append(item)
        for note,items in groups.items():
            desired=3 if voice in ('horn','bones','trumpet','tuba','vc','bow','chop','timps') else 2
            item=min(items,key=lambda n:(abs(velocity(n['path'])-desired),n['path']))
            if voice=='piano' and note[-1] not in '23456':continue
            if voice=='solo' and note[-1] not in '3456':continue
            chosen.append((voice,note,item))
    for voice,pat in [('boom','BDrumNewhit'),('low','bassdrum'),('snap','Snare2-HitSN'),
                      ('swish','susCymb1-cresc-Median'),('clang','cymbal-crash1'),
                      ('gong','gongHit'),('metal','Anvil'),('tamb','Tamb1-Hit'),
                      ('shaker','Tamb1-Shake'),('rattle','Snare2-rollSN')]:
        eligible=[item for item in wavs if item['path'].startswith('Percussion/'+pat)]
        if eligible:chosen.append((voice,'one',eligible[int((len(eligible)-1)*.77)]))
    return chosen

def obtain(row):
    tag,note,item=row
    dest=BANK/f'{tag}-{note}.wav'
    if dest.is_file() and dest.stat().st_size==item['size']:
        data=dest.read_bytes()
        if hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==item['sha']:return True
    for i in range(3):
        try:
            url=URL+urllib.parse.quote(item['path'],safe='/')
            data=urllib.request.urlopen(url,timeout=32).read()
            if len(data)!=item['size'] or not data.startswith(b'RIFF'):raise ValueError('unexpected file')
            blob=b'blob '+str(len(data)).encode()+b'\0'+data
            if hashlib.sha1(blob).hexdigest()!=item['sha']:raise ValueError('source changed')
            dest.write_bytes(data)
            return True
        except Exception as ex:
            problem=str(ex)
            time.sleep(.35)
    print('Missing',tag,note,problem,flush=True)
    return False

if __name__=='__main__':
    BANK.mkdir(parents=True,exist_ok=True)
    entries=catalogue()
    (BANK/'selection.json').write_text(json.dumps(entries,indent=2),encoding='utf8')
    count=len(entries)
    print(count,'instrument notes,',round(sum(x[2]['size'] for x in entries)/1e6,1),'MB',flush=True)
    start=time.perf_counter();success=0
    with pool.ThreadPoolExecutor(max_workers=6) as workers:
        tasks=[workers.submit(obtain,row) for row in entries]
        for i,t in enumerate(pool.as_completed(tasks),1):
            success+=t.result()
            if i in (1,3,8,count) or not i%max(1,count//5):
                print(i,'/',count,'in',round(time.perf_counter()-start,2),'s, complete',success,flush=True)
    if success!=count:raise SystemExit(1)
