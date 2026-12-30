import numpy as np, json, subprocess, imageio_ffmpeg as ff
from pathlib import Path
from scipy import ndimage as nd, signal
F=ff.get_ffmpeg_exe()
R=48000
root=Path('film_up')
src=Path('../../初版/森林向上-US英文振屏结束页版.mp4')
dest=Path('待确认')/('如何变强_916_Lumberdog_攻略_US_LH_261229_人声优先.mp4')
def read(f,n=2,t=46.20):
    return np.frombuffer(subprocess.check_output([F,'-nostdin','-v','error','-i',str(f),'-t',str(t),'-vn','-ar',str(R),'-ac',str(n),'-f','f32le','-'],timeout=45),np.float32).reshape(-1,n)
def rms(x):
    return np.sqrt(np.mean(x*x)+1e-14)
def db(x):
    return round(20*np.log10(max(1e-10,float(x))),3)
v=read(root/'英文男声对齐.wav',1).ravel()
N=len(v)
assert N==2024000
base=read(src)
events=sorted(json.loads((root/'audio_timecodes.json').read_text(encoding='utf8'))['events'],key=lambda x:x['t'])
sentences=json.loads((root/'voice_en.json').read_text(encoding='utf8'))
names={'SFX_Hit','SFX_Critical','SFX_ObstacleBreak','SFX_RollingWood','UI_CoinPickup'}
assets={}
for f in Path('source_work/Idle_Gunner_DogTree').rglob('*.mp3'):
    if f.stem in names and f.stem not in assets:
        y=read(f,1,2).ravel()
        y=y/max(np.max(abs(y)),1e-6)
        assets[f.stem]=y[max(0,np.flatnonzero(abs(y)>.025)[0]-60):]
        if len(assets)==len(names):break
assert len(assets)==len(names)
fx=np.zeros(N)
rng=np.random.default_rng(4129)
def add(t,name,level,ms,pitch=1.,offset=0):
    a=round(t*R)
    z=assets[name][round(offset*R):]
    m=min(round(ms*R/1000),int(len(z)/pitch),N-a)
    if m<100:return
    u=np.arange(m)/R
    z=np.interp(np.arange(m)*pitch,np.arange(len(z)),z)
    z*=np.minimum(1,u/.001)*np.sin(np.minimum(1,(u[-1]-u)/min(.035,u[-1]*.4))*np.pi/2)**2
    fx[a:a+m]+=z*level
# One short crack per group of trees. Prioritize gold drops when several land together.
gold=[x['t'] for x in events if x.get('k')=='gold' and x['type']=='tree_drop']
cards=[x['t'] for x in events if x['type']=='upgrade']+[23.7208]
lastHit=lastDrop=-10
hits=[]; drops=[]
for e in events:
    t=e['t']
    if e['type']=='hit' and t-lastHit>.096:
        lastHit=t;hits.append(t)
        add(t,'SFX_Hit',.31,72,rng.uniform(.88,1.06))
        if e.get('level',0)>=1 or min(abs(t-g) for g in gold)<.85:
            add(t+.003,'SFX_Critical',.071,94,rng.uniform(.94,1.10),.028)
    if e['type']=='tree_drop':
        rare=e.get('k')=='gold'
        if not rare and (t-lastDrop<.183 or min(abs(t-g) for g in gold)<.18):continue
        lastDrop=t;drops.append(t)
        add(t,'SFX_RollingWood',.19 if rare else .125,85,rng.uniform(.86,1.03))
        add(t+.009,'SFX_ObstacleBreak',.19 if rare else .121,146 if rare else 107,rng.uniform(.94,1.09),.163)
        if rare:
            for j,pitch in enumerate([.93,1.05,1.16]):
                add(t+.096+.051*j,'UI_CoinPickup',.109-.015*j,63,pitch)
# Avoid masking the consonants. Restrict gain changes to the added layer.
band=signal.butter(2,[1050,4300],btype='bandpass',fs=R,output='sos')
fx-=.52*signal.sosfiltfilt(band,fx)
fx=signal.sosfilt(signal.butter(2,88,btype='highpass',fs=R,output='sos'),fx)
def envelope(y,ms):
    return np.sqrt(np.maximum(0,nd.uniform_filter1d(y.astype(float)**2,round(ms*R/1000))))
speech=nd.maximum_filter1d(envelope(v,14),size=7201,origin=2160)
speech=nd.uniform_filter1d(np.clip((speech-.008)/.075,0,1),1920)
fx*=1-.32*speech
for t in cards:
    sl=slice(round((t-.14)*R),round((t+.6)*R))
    fx[sl]*=np.interp(np.arange(len(fx[sl]))/R,[0,.12,.48,.74],[1,.28,.28,1])
# Short-window power ceiling for simultaneous hits and breaks.
ceiling=.048-.016*speech
duck=np.minimum(1,ceiling/np.maximum(envelope(fx,55),1e-6))
fx*=nd.uniform_filter1d(nd.minimum_filter1d(duck,1729),1441)
# Preserve the submitted mix even at peaks. Use available headroom only for new transients.
headroom=np.maximum(0,.851-np.max(abs(base[:N]),axis=1))
safe=np.minimum(1,headroom/np.maximum(abs(fx),1e-7))
fx*=nd.uniform_filter1d(nd.minimum_filter1d(safe,481),385)
mix=base.copy()
mix[:N]+=fx[:,None]
print('hits/drops',len(hits),len(drops),'added/voice dB',db(rms(fx)/rms(v)),'added peak',db(max(abs(fx))),'max55ms',db(max(envelope(fx,55))))
for label,times in [('hit',hits),('wood',drops),('gold',gold)]:
    def window(t):return slice(round(R*t),round((t+.08)*R))
    changes=[db(rms(mix[window(t)]-v[window(t),None])/rms(base[window(t)]-v[window(t),None])) for t in times]
    print(label,'SFX change dB p10/median/p90',np.percentile(changes,[10,50,90]))
if __name__=='__main__':
    dest.parent.mkdir(exist_ok=True)
    subprocess.run([F,'-nostdin','-v','error','-y','-i',str(src),'-f','f32le','-ar',str(R),'-ac','2','-i','-','-map','0:v:0','-map','1:a:0','-t',str(len(mix)/R),'-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',str(dest)],input=mix.astype('<f4').tobytes(),check=True,timeout=75)
    print(dest.resolve())

