"""One film clock. Asset identifiers are stable across the orchestral and long-take editions."""
import numpy as np
from dataclasses import dataclass

BAR=2.4
@dataclass(frozen=True)
class Part:
    id:int
    begin:float
    end:float
    title:str
    ordinal:int=0
    en:str=''
    date:str=''
    picked:float=0.
    offset:float=0.

PARTS=[
 Part(0,0.,14.4,'撒哈拉岩画',1,'Saharan Rock Art','约公元前 4000 年',10.95),
 Part(1,14.4,24.,'第一道光',picked=19.8),
 Part(2,24.,38.4,'埃及壁画',2,'Egyptian Wall Painting','约公元前 1300 年',30.12),
 Part(10,38.4,45.6,'汉画像石拓片',3,'Han Stone Rubbing','约公元 100 年',42.1),
 Part(11,45.6,52.8,'唐代白描',4,'Tang Line Drawing','约公元 750 年',49.3),
 Part(3,52.8,72.,'宋代山水',5,'Song Landscapes','约公元 1000 年',64.51,14.4),
 Part(12,72.,81.6,'清明上河图',6,'Along the River','约公元 1100 年',76.6),
 Part(13,81.6,88.8,'玛雅抄本',7,'Maya Codex','约公元 1200 年',85.8),
 Part(14,88.8,98.4,'莫卧儿细密画',8,'Mughal Miniature','约公元 1600 年',95.56),
 Part(15,98.4,105.6,'八大山人写意',9,'Bada Shanren','约公元 1690 年',99.86),
 Part(16,105.6,112.8,'爪哇皮影戏',10,'Wayang Kulit','约公元 1800 年',109.73),
 Part(4,112.8,127.2,'浮世绘',11,'Ukiyo-e','1830 年代',117.30,55.2),
 Part(5,127.2,144.,'风暴眼',picked=136.97,offset=55.2),
 Part(6,144.,158.4,'星月夜',12,'The Starry Night','1889 年',149.8,55.2),
 Part(17,158.4,165.6,'呐喊',13,'The Scream','1893 年',162.13),
 Part(18,165.6,172.8,'诺斯费拉图',14,'Nosferatu','1922 年',169.44),
 Part(19,172.8,182.4,'示波器矢量图',15,'Oscilloscope Vectors','1950 年代',175.42),
 Part(20,182.4,189.6,'8-bit 像素游戏',16,'Eight-bit Arcade','1980 年代',185.91),
 Part(21,189.6,196.8,'早期聊天窗口',17,'Dial-up Chat','2000 年代',194.15),
 Part(22,196.8,206.4,'蒸汽波',18,'Vaporwave','2010 年代',203.14),
 Part(23,206.4,213.6,'竖屏短视频',19,'Vertical Video','2020 年代',210.5),
 Part(24,213.6,223.2,'代码美学',20,'Code Aesthetics','2020 年代',221.26),
 Part(7,223.2,237.6,'不夜港',picked=236.34,offset=120.),
 Part(8,237.6,264.,'灯塔',picked=260.43,offset=120.),
 Part(9,264.,268.8,'回到石壁',picked=266.4,offset=120.),
 Part(25,268.8,280.8,'鹈鹕本人',picked=276.54)
]
BY_ID={p.id:p for p in PARTS}
ORDER=[p.id for p in PARTS]
INDEX={p.id:i for i,p in enumerate(PARTS)}
PLATES=[p for p in PARTS if p.ordinal]
CUTS=np.array([p.begin for p in PARTS]+[PARTS[-1].end])
NAMES=tuple(p.title for p in PARTS)
LENGTH=PARTS[-1].end
FRAMES=round(LENGTH*60)
assert len(PLATES)==20 and all(a.end==b.begin for a,b in zip(PARTS,PARTS[1:]))
def index_at(t):
    return max(0,min(len(PARTS)-1,int(np.searchsorted(CUTS,t,'right')-1)))
def chapter(t):
    return PARTS[index_at(t)].id
def display_time(t):
    # A fourfold repeat of half a beat. The camera continues on the dolly.
    if 199.2<=t<200.4:return 199.2+((t-199.2+.00000001)%.30)
    return t
def crossover(t):
    i=index_at(t)
    for j in [i,i+1]:
        if j<1 or j>=len(PARTS):continue
        new=PARTS[j]
        if new.id in (9,25):continue
        # Short, bolder frame at the glass of the extinguished lamp.
        halfspan=.72 if new.id==6 else .93 if new.id==19 else 1.22
        q=(t-new.begin)/halfspan
        if -1.<q<1.:return PARTS[j-1].id,new.id,q
    return None
