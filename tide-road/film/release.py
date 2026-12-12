"""Author the single 4K Scope release. The screening room reads this same file."""
from pathlib import Path
import json
import subprocess
import argparse
import sys
from story import LENGTH,NAMES,CUTS,FRAMES
from render import TEMP,HERE

RELEASE=HERE.parent/'成片'
MIX=TEMP/'mix'/'tide.wav'
MASTER=RELEASE/'归潮公路·画中游-4K60.mp4'
SCORE=RELEASE/'归潮公路·画中游-原声配乐.flac'
WEB=RELEASE/'归潮公路·画中游-放映室.html'
FF=['ffmpeg','-v','error','-hide_banner','-nostdin','-y']
def inspect(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-show_chapters',
              '-print_format','json',str(path)],encoding='utf-8'))

def chapters():
    entries=[';FFMETADATA1','title=归潮公路 · 画中游','comment=鹈鹕测试 · The Tide Road in Twenty Pictures / 2.40:1']
    for j,name in enumerate(NAMES):
        entries.extend(['[CHAPTER]','TIMEBASE=1/1000',f'START={round(CUTS[j]*1000)}',f'END={round(CUTS[j+1]*1000)}',
                        'title='+name])
    path=TEMP/'markers.ffmeta'
    path.write_text('\n'.join(entries)+'\n',encoding='utf-8')
    return path

def verify(path,width,codec):
    meta=inspect(path)
    streams=meta['streams']
    v=next(s for s in streams if s['codec_type']=='video')
    a=next(s for s in streams if s['codec_type']=='audio')
    assert v['width']==width and v['height']==int(width/2.4)
    assert v['codec_name']==codec and v['avg_frame_rate']=='60/1'
    assert int(v['nb_frames'])==FRAMES and float(v['start_time'])==0.
    assert float(v['duration'])==LENGTH and abs(float(a['duration'])-LENGTH)<.001
    assert a['codec_name']=='aac' and int(a['sample_rate'])==48000 and a['channels']==2 and float(a['start_time'])==0.
    assert v['pix_fmt']==('yuv420p10le' if codec=='hevc' else 'yuv420p')
    assert v['color_space']==v['color_primaries']==v['color_transfer']=='bt709'
    assert len(meta['chapters'])==len(NAMES)
    assert [c['tags']['title'] for c in meta['chapters']]==list(NAMES)
    assert all(abs(float(c['start_time'])-a)<.001 and abs(float(c['end_time'])-b)<.001
               for c,a,b in zip(meta['chapters'],CUTS,CUTS[1:]))
    print(path.name,codec,v['profile'],v['pix_fmt'],v['width'],v['height'],v['nb_frames'],'frames',
        a['codec_name'],a['bit_rate'],'bps',a['duration'],'s',len(meta['chapters']),'chapters',round(path.stat().st_size/1e6,1),'MB')

def join(name,output):
    source=TEMP/(name+'.mp4')
    video=next(v for v in inspect(source)['streams'] if v['codec_type']=='video')
    assert video['codec_name']=='hevc'
    dest=TEMP/(output.stem+'.muxing.mp4')
    subprocess.run(FF+['-i',str(source),'-i',str(MIX),'-f','ffmetadata','-i',str(chapters()),
        '-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-c:v','copy','-tag:v','hvc1',
        '-bsf:v','hevc_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
        '-c:a','aac','-b:a','320k','-ar','48000','-metadata:s:a:0','title=归潮公路 · 立体声',
        '-metadata:s:a:0','language=und','-movflags','+faststart+write_colr',str(dest)],check=True)
    verify(dest,video['width'],'hevc')
    dest.replace(output)
    print('Delivered',output,flush=True)


if __name__=='__main__':
    opt=argparse.ArgumentParser()
    opt.add_argument('which',choices=['master','workprint','check'])
    opt.add_argument('--name',default='negative')
    arg=opt.parse_args()
    RELEASE.mkdir(exist_ok=True,parents=True)
    if arg.which=='master':join(arg.name,MASTER)
    elif arg.which=='workprint':join(arg.name,TEMP/(arg.name+'-sound.mp4'))
    else:verify(MASTER,3840,'hevc')
