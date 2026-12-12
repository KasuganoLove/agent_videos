"""Compile the three persisting CRT silhouettes and the current joint transforms.
The cache contains only model matrices and vector-valued scene parameters.
We keep the original float bit patterns through byte shuffle and delta prediction.
"""
from encode import *
from time import perf_counter

def unpack(sampling):
    p=DATA/f'e19-{sampling}.anim'
    with p.open('rb') as f:
        version,e,first,count,knots,width,num,bones=head(f.read(32))
        clock=np.fromfile(f,'<f4',knots);default=np.fromfile(f,'<f4',width)
        index=np.fromfile(f,'<u4',num)
        values=np.fromfile(f,'<f4').reshape(count,knots,num)
        xy=np.r_[108:111,112:115]
        tracks=[]
        for j in range(4):
            start=192+j*(bones*16+24)
            headpos=xy if not j else np.arange(start-8,start-5)
            select=np.r_[headpos,np.arange(start,start+bones*16)]
            remap=np.full(width,-1,dtype=np.int32);remap[index]=np.arange(num)
            chosen=remap[select]
            use=chosen!=-1
            block=np.broadcast_to(default[select],(count,knots,len(select))).copy()
            block[:,:,use]=values[:,:,chosen[use]]
            tracks.append(block)
        return first,np.concatenate(tracks,axis=-1)
def compile_table():
    m=make_model(19)
    slots=geometric_data(m,19,DATA/'unused',False)
    first,all16=unpack(16)
    _,three=unpack(3)
    source=np.concatenate([all16,three[:,1:2,:]],axis=1)
    n,s,d=source.shape
    const=source[0,0].copy()
    ids=np.flatnonzero(np.any(source!=const,axis=(0,1)))
    # Produce byte planes in manageable memory, model order x shutter times.
    target=DATA/'beam.bin'
    with target.open('wb') as f:
        put(f,first,n,s,d,len(slots),len(ids))
        emit(f,slots,'<i4');emit(f,ids,'<i4');emit(f,const)
        for offset in range(0,len(ids),128):
            use=ids[offset:offset+128]
            v=source.reshape(-1,d)[:,use].view('<u4')
            delta=np.diff(v,axis=0,prepend=np.zeros((1,len(use)),'<u4'))
            emit(f,np.ascontiguousarray(delta).view('u1').reshape(n*s,len(use),4).transpose(1,2,0),'u1')
    print('Vertex transforms',n,s,d,len(ids),'size',target.stat().st_size)
if __name__=='__main__':compile_table()
