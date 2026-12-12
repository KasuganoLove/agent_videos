"""A short, unbroken extract from one of the final 4K reels."""
from reels import *
from time import perf_counter

EXCERPT=RELEASE/'归潮公路·画中游-纸上行旅.mp4'
def passage():
    first,last=ENDS[1:3]
    total=check(1)
    report=TEMP/'passage-mux.mp4'
    # No picture dissolves or retiming. Only the outer audio handles fade.
    duration=last-first
    command=FF+['-stats_period','0.6','-progress','pipe:1','-i',str(filename(1)),
        '-ss',str(first),'-t',str(duration),'-i',str(MIX),'-map','0:v','-map','1:a',
        '-af',f'afade=t=in:d=0.32,afade=t=out:st={duration-.6:.3f}:d=0.60',
        '-c:v','copy','-tag:v','hvc1',
        '-bsf:v','hevc_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',
        '-c:a','aac','-b:a','320k','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
        '-metadata','title=归潮公路 · 画中游 / 纸上行旅','-movflags','+faststart+write_colr',str(report)]
    job=subprocess.Popen(command,stdout=subprocess.PIPE,encoding='utf8');t0=perf_counter()
    for line in job.stdout:
        if not line.startswith('frame='):continue
        done=int(line.split('=')[1])
        elapsed=perf_counter()-t0
        if done:print(f'{done}/{total} frames | {elapsed:.3f} s | {done/elapsed:.2f} fps',flush=True)
    if job.wait():raise RuntimeError('Could not encode excerpt')
    meta=inspect(report)
    v=next(s for s in meta['streams'] if s['codec_type']=='video')
    a=next(s for s in meta['streams'] if s['codec_type']=='audio')
    assert int(v['nb_frames'])==total and v['avg_frame_rate']=='60/1'
    assert float(a['duration'])==float(v['duration'])==duration
    assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'])==(3840,1600,'hevc','yuv420p10le')
    subprocess.run(FF+['-xerror','-i',str(report),'-f','null','-'],check=True)
    report.replace(EXCERPT)
    print('Complete',EXCERPT.name,total,'frames',duration,'seconds')
if __name__=='__main__':passage()
