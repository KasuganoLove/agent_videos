"""Print the isolated concert score with artwork and a gapless AAC for the screening room."""
from pathlib import Path
import json
import subprocess
from mix import print_mix, MIX,RATE,LEN
from PIL import Image

if __name__=='__main__':
    release=Path(__file__).resolve().parents[1]/'成片'
    master=release/'归潮公路·画中游-原声配乐.flac'
    print_mix(1.117,True)
    wav=MIX/'album.wav'
    art=MIX/'album-cover.jpg'
    with Image.open(release/'归潮公路·画中游-海报.jpg') as photo:
        photo.resize((1536,640),Image.Resampling.LANCZOS).save(art,quality=94)
    command=['ffmpeg','-nostdin','-v','error','-hide_banner','-y','-i',str(wav)]
    tags=['-metadata','title=归潮公路 · 画中游','-metadata','genre=Soundtrack','-metadata','album=归潮公路 · 画中游',
          '-metadata','comment=原创管弦与电子配乐 · 无环境声与拟音']
    subprocess.run(command+['-i',str(art),'-map','0:a','-map','1:v','-c:a','flac','-compression_level','8',
         '-c:v','copy','-disposition:v:0','attached_pic','-metadata:s:v:0','title=归潮公路 · 画中游',
         '-metadata:s:v:0','comment=Cover (front)',*tags,str(master)],check=True)
    subprocess.run(command+['-map','0:a','-c:a','aac','-b:a','224k','-movflags','+faststart',*tags,str(MIX/'score.m4a')],check=True)
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(master)],encoding='utf-8'))
    print('Audio',master)
    audio=next(t for t in meta['streams'] if t['codec_type']=='audio')
    assert audio['codec_name']=='flac' and int(audio['sample_rate'])==RATE and audio['channels']==2
    assert int(audio['duration_ts'])==LEN and int(audio['bits_per_raw_sample'])==24
    print('Verified 24 bit / 48000 Hz ·',LEN,'samples per channel')
