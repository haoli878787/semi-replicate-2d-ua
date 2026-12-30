import numpy as np,json,subprocess,imageio_ffmpeg as ff,random,wave
from pathlib import Path
from scipy.signal import resample
F=ff.get_ffmpeg_exe();R=48000;random.seed(23)
def read(f,n=2):
 return np.frombuffer(subprocess.check_output([F,'-v','error','-i',str(f),'-ar',str(R),'-ac',str(n),'-f','f32le','-']),np.float32).reshape(-1,n)
root=Path('film_up');src=Path('../../初版/森林向上-US英文振屏结束页版.mp4')
base=read(src);N=len(base);e=json.loads((root/'audio_timecodes.json').read_text(encoding='utf8'))['events']
names=['Hit','Critical','GunFire','ShotgunFire','RocketLaunch','RocketExplosion','Laser','ObstacleBreak','RollingWood','WeaponMerge','WeaponStarUp','CoinPickup','Cutwind']
assets={}
for n in names:
 fs=list(Path('source_work/Idle_Gunner_DogTree').rglob(f'SFX_{n}.mp3'))+list(Path('source_work/Idle_Gunner_DogTree').rglob(f'UI_{n}.mp3'))
 if not fs:continue
 z=read(fs[0],1).ravel().copy(); z/=max(.001,np.max(np.abs(z))); j=np.flatnonzero(abs(z)>.025)[0] if np.any(abs(z)>.025) else 0
 assets[n]=z[max(0,j-120):]
def put(dst,t,z,g=1,pitch=1):
 a=max(0,round(t*R)); q=z
 if pitch!=1:q=resample(z,max(1,round(len(z)/pitch)))
 q=q[:max(0,N-a)];dst[a:a+len(q),:]+=q[:,None]*g
# lower bed around emphasized moments, preserving voice and existing texture
bed=base.copy()
focus=[]
for x in e:
 if x['type'] in ('hit','tree_drop','upgrade','weapon_pick'): focus.append((x['t']-.045,x['t']+.42))
for a,b in focus:
 i=max(0,round(a*R));j=min(N,round(b*R));u=np.linspace(0,1,j-i)
 bed[i:j]*=(.82-.25*np.sin(np.pi*u))[:,None]
fx=np.zeros((N,2))
for x in e:
 t=x['t'];k=x['type'];lv=x.get('level',0)
 if k=='shot':
  n=['GunFire','ShotgunFire','RocketLaunch','Laser'][lv]
  put(fx,t,assets.get(n,assets['GunFire']),[.20,.24,.22,.17][lv])
  if lv==2:put(fx,t+.08,assets.get('RocketLaunch',assets['GunFire']),.12,.86)
 elif k=='hit':
  put(fx,t,assets['Hit'],.52)
  put(fx,t+.012,assets['Critical'],.26,pitch=1.18 if lv>0 else 1)
  put(fx,t+.022,assets['Cutwind'],.10)
 elif k=='tree_drop':
  put(fx,t-.025,assets['ObstacleBreak'],.58)
  put(fx,t+.055,assets['RollingWood'],.52)
  if x.get('k')=='gold':
   for j in range(7):put(fx,t+.12+j*.045,assets['CoinPickup'],.23,pitch=1+random.uniform(-.16,.22))
 elif k in ('coin_pick','gem_pick'):
  put(fx,t,assets['CoinPickup'],.16,pitch=1+random.uniform(-.1,.2))
 elif k=='weapon_pull':put(fx,t,assets['Cutwind'],.12)
 elif k=='weapon_pick':put(fx,t,assets['WeaponStarUp'],.30)
 elif k=='upgrade':
  put(fx,t,assets['WeaponMerge'],.54)
  put(fx,t+.08,assets['WeaponStarUp'],.42)
  put(fx,t+.18,assets['Critical'],.18,pitch=.82)
# limiter-like soft clip
mix=np.tanh((bed+fx)*1.05)*.66
dest='森林向上-US打击音效强化版.mp4'
subprocess.run([F,'-v','error','-y','-i',str(src),'-f','f32le','-ar',str(R),'-ac','2','-i','-','-map','0:v','-map','1:a','-c:v','copy','-af','alimiter=limit=0.82:level=false:latency=true','-c:a','aac','-b:a','256k','-movflags','+faststart',dest],input=mix.astype('f').tobytes(),check=True)
# quick impact report
print('assets',sorted(assets),'rms',round(float(np.std(base)),4),round(float(np.std(fx)),4),round(float(np.std(mix)),4))



