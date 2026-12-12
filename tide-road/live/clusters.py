"""Conservative, draw-order-preserving bounds. Animation, particles and wave
deformation are never culled using their bind-pose positions."""
from encode import *
STEP=3*2048
def bounds(path):
    result=[]
    with path.open('rb') as f:
        _,e,count,_=head(f.read(16))
        for _ in range(count):
            flags,nv,nf,pad=head(f.read(16))
            v=np.fromfile(f,dtype='<f4',count=nv*14).reshape(nv,14)
            faces=np.fromfile(f,dtype='<u4',count=nf)
            if flags&(4|16|32) or nf<STEP*3:
                result.append(None);continue
            k=v[:,9];kind=np.where(k<0,-k-1,k).astype(np.int32)
            move=(v[:,10]!=0)|np.isin(kind,[23,24,25,26,28,29,33,34,35,47,56])
            blocks=[]
            for a in range(0,nf,STEP*64):
                face=faces[a:a+64*STEP]
                if len(face)%STEP:face=np.pad(face,(0,STEP-len(face)%STEP),mode='edge')
                sub=face.reshape(-1,STEP)
                point=v[sub,:3].reshape(-1,STEP,3)
                lo=point.min(axis=1);hi=point.max(axis=1)
                means=(lo+hi)*.5
                spread=(hi-lo)*.5+.31
                spread[move[sub].any(axis=1)]=100000
                blocks.append(np.column_stack((means,spread)))
            boxes=np.vstack(blocks)
            result.append(boxes.round(4).tolist())
    return result
def main():
    flat={}
    for e in LAYERS:flat[e]=bounds(DATA/f'e{e:02}.geo')
    h=WEB/'bounds.json'
    h.write_text(json.dumps([STEP,flat],separators=(',',':')),encoding='ascii')
    print('Mesh runs',sum(len(b) for row in flat.values() for b in row if b),h.stat().st_size)
if __name__=='__main__':main()
