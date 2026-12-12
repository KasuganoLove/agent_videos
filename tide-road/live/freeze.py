"""Build a single native projector. All build scratch stays in codex_tmp/live63.
The executable bundles neither the HTML engine nor any movie file.
"""
from pathlib import Path
import os,sys,shutil,subprocess,importlib.metadata as md,ctypes
import time
HERE=Path(__file__).resolve().parent
FILM=HERE.parent/'film'
PROJECT=HERE.parents[1]
TEMP=PROJECT/'codex_tmp'/'live63'
DATA=TEMP/'data'
ART=TEMP/'atlas'
DEST=TEMP/'native'
STAGE=TEMP/'source'
NAME='画中游'
def build():
    for directory in (ART,DEST,STAGE):directory.mkdir(exist_ok=True)
    # Preserve the real module layout. Do not let the temporary one-file
    # bootstrap write a second cache next to its extraction directory.
    for p in FILM.glob('*.py'):
        if p.stem in ('qc','release','registration','cues','blocking','contours','reels','passage','screening','mount','stills',
                      'keyart','continuity'):continue
        src=p.read_text(encoding='utf8')
        if p.name=='render.py':
            src=src.replace("TEMP=BASE/'codex_tmp'/'atlas63'","TEMP=HERE/'art'")
        (STAGE/p.name).write_text(src,encoding='utf8')
    for file in ['engine','projector','screen','beam','probe','sound']:
        shutil.copy2(HERE/(file+'.py'),STAGE/(file+'.py'))
    for file in ['sound.pcm','beam.bin']:
        shutil.copy2(DATA/file,ART/file)
    for p in DATA.glob('*.tex'):
        if p.name!='noise.tex':shutil.copy2(p,ART/p.name)
    shutil.copy2(PROJECT/'codex_tmp'/'atlas63'/'silk-01.npy',ART/'silk-01.npy')
    shutil.copy2(HERE.parent/'成片'/'归潮公路·画中游-海报.jpg',ART/'key.jpg')
    # Collect the installed distributions' notices unmodified.
    messages=['归潮公路 · 画中游   /   Windows projector','',
              'The artwork, actions and score belong to this film project. VSCO 2 Community Edition, CC0 1.0.',
              'https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e',
              'https://versilian-studios.com/vsco-community/','',
              'Bundled runtime components','\nPython '+sys.version+'\n',
              (Path(sys.base_prefix)/'LICENSE.txt').read_text(encoding='utf8',errors='replace')]
    for key in ['Pillow','numpy','scipy','mapbox-earcut','moderngl','glcontext','glfw','pyinstaller']:
        dist=md.distribution(key)
        messages.extend(['\n\n'+key+' '+dist.version+'\n'])
        for file in dist.files or []:
            if file.name.lower().startswith(('license','copying','notice')) and '.dist-info' in str(file):
                p=dist.locate_file(file)
                if p.is_file():messages.append(p.read_text(encoding='utf8',errors='replace'))
    if (HERE/'glfw-notice.txt').is_file():messages.append((HERE/'glfw-notice.txt').read_text(encoding='utf8'))
    (ART/'CREDITS.txt').write_text('\n'.join(messages),encoding='utf8')
    from PIL import Image,ImageDraw
    image=Image.new('RGBA',(256,256),(0,0,0,0))
    d=ImageDraw.Draw(image)
    d.rounded_rectangle((0,0,255,255),56,fill='#102c36')
    d.arc((32,23,223,214),165,374,'#e8bc78',10)
    d.polygon([(90,147),(116,80),(143,80),(166,147)],'#f9c683')
    d.polygon([(98,72),(128,48),(160,72)],'#d7563e')
    for j in range(3):
        d.line((38+12*j,151+j*22,218-12*j,151+j*22),'#eeb977',9)
    d.rectangle((120,84,137,112),'#122630')
    icon=TEMP/'lantern.ico'
    image.save(icon,sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])
    main=STAGE/'projector.py'
    glfw_path=Path(md.distribution('glfw').locate_file('glfw'))
    libs=[glfw_path/'glfw3.dll',glfw_path/'msvcr120.dll']
    config=[sys.executable,'-m','PyInstaller','--noconfirm','--onefile','--windowed','--noupx',
          '--workpath',str(TEMP/'bundle-build'),'--specpath',str(TEMP),'--distpath',str(DEST),
          '--paths',str(STAGE),'--name',NAME,'--icon',str(icon),'--add-data',str(ART)+';art',
          '--hidden-import','glcontext.wgl','--exclude-module','tkinter','--exclude-module','matplotlib']
    for suffix in ('*.glsl','*.frag','*.vert','*.comp'):
        for path in FILM.glob(suffix):
            config.extend(['--add-data',str(path)+';.'])
    for file in libs:config.extend(['--add-binary',str(file)+';glfw'])
    config.append(str(main))
    total=100
    checkpoints={'Initializing module dependency graph':4,'Analyzing base_library':8,'Analyzing ':14,
                'hook-numpy':22,'hook-scipy':28,'hook-PIL':37,'Processing module hooks':42,'Performing binary vs':45,
                'Looking for dynamic libraries':49,'Analyzing run-time hooks':57,'Building PYZ':63,'Building PKG':69,
                'PKG (CArchive)':71,'completed successfully for PKG':87,'Building EXE':92,'Appending PKG':96}
    at=1;start=time.perf_counter()
    work=subprocess.Popen(config,cwd=STAGE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf8',errors='replace',bufsize=1)
    out=TEMP/'build-log.txt'
    with out.open('w',encoding='utf8') as f:
        for line in work.stdout:
            f.write(line);f.flush()
            for token,i in checkpoints.items():
                if token in line and at<i:
                    at=i;print(line.strip()[:110],flush=True)
    if work.wait()!=0:
        print(out.read_text(encoding='utf8')[-1600:])
        raise RuntimeError('Could not build the native application')
    exe=DEST/(NAME+'.exe')
    print('Executable',exe.name,exe.stat().st_size,'bytes',round(time.perf_counter()-start,1),'s')
if __name__=='__main__':build()
