from voice_priority import R,N,F,root,src,read,base,events,sentences,v,fx,speech,db,rms,envelope,cards
import numpy as np, subprocess, hashlib, json
from scipy import signal,ndimage as nd
from pathlib import Path
dst=Path('待确认')/('如何变强_916_Lumberdog_攻略_US_LH_261229_武器分阶段音效.mp4')
assets=Path('source_work/Idle_Gunner_DogTree/Assets')
audio=assets/'GameMain/AudioClip/SFX'
paths={s:audio/('SFX_'+s+'.mp3') for s in ['ShotgunFire','Reload','RocketLaunch','RocketExplosion','Laser','GunFire']}
paths['Pistol']=assets/'3rd/Epic Toon FX/Sound/etfx_shoot_pistol02.wav'
clips={}
for k,f in paths.items():
    x=read(f,1,2).ravel().astype(float)
    x/=np.max(abs(x))
    clips[k]=x[np.flatnonzero(abs(x)>.025)[0]:]
# Match both paths in the original mix, including the lookahead on the first bus.
old=np.load(root/'legacy_weapon_delta.npy')[:N]
env=np.sqrt(np.mean(v.reshape(-1,400)**2,axis=1))
vol=1-.35*np.clip(np.convolve(np.clip(env/.055,0,1),np.ones(20)/20,'same')*1.55,0,1)
g=np.interp(np.arange(N)/400,np.arange(len(env)),vol)
old=g*(.46*old+.79*.525*np.pad(old[:-238],(238,0)))
bed=base[:N]-v[:,None]-old[:,None]*[1,.94]
rng=np.random.default_rng(3543)
guns=np.zeros(N)
shots=[e for e in events if e['type']=='shot']
hits=[e for e in events if e['type']=='hit']
assert len(shots)==len(hits)==68
def fire(t,name,start,duration,pitch,target,lo,hi,rel,decay=0):
    i=round(t*R)
    z=clips[name]
    count=min(round(R*duration),N-i,int((len(z)-start*R-1)/pitch))
    u=np.arange(count)/R
    y=np.interp((start+u*pitch)*R,np.arange(len(z)),z)
    y=signal.sosfilt(signal.butter(2,[lo,hi],fs=R,btype='bandpass',output='sos'),y)
    # Keep the transient. Only taper the leading millisecond and the actual tail.
    y*=np.sin(np.clip(u/.001,0,1)*np.pi/2)**2*np.sin(np.clip((u[-1]-u)/rel,0,1)*np.pi/2)**2
    y*=np.exp(-decay*u)
    y=np.tanh(1.45*y/np.max(abs(y)))
    y*=target/max(envelope(y,40))
    guns[i:i+count]+=y
for j,(sh,h) in enumerate(zip(shots,hits)):
    t=sh['t']; end=h['t']; flight=end-t; lv=sh['level']
    assert 0<flight<.4
    vel=rng.uniform(.94,1.055)
    if lv==0:
        fire(t,'Pistol',.003,.111,rng.uniform(1.11,1.24),.048*vel,300,8500,.046,9)
        fire(t+.007,'GunFire',.058,.045,1.02,.009,1000,8900,.023)
    elif lv==1:
        fire(t,'ShotgunFire',.103,.262,rng.uniform(1.16,1.26),.073*vel,76,8600,.105,6)
        fire(t+.005,'ShotgunFire',.211,.128,.95,.026,520,7600,.06,9)
        fire(t+.244,'Reload',.097,.129,rng.uniform(.95,1.05),.021,650,7500,.052)
    elif lv==2:
        fire(t,'RocketLaunch',.033,min(.307,flight+.048),rng.uniform(.94,1.06),.049*vel,185,6300,.058,1.7)
        fire(end,'RocketExplosion',.048,.253,rng.uniform(1.05,1.13),.070*vel,62,4600,.088,4.5)
    else:
        pitch=1.47 if flight<.20 else rng.uniform(1.04,1.14)
        fire(t,'Laser',.049,min(.355,flight+.045),pitch,.049*vel,390,8500,.065,1.85)
        fire(end,'Laser',.193,.085,1.48,.022,720,8700,.048,6)
# Sidechain only the effects, leaving the narration at unity gain.
ui=np.ones(N)
for t in cards:
    sl=slice(round((t-.13)*R),round((t+.79)*R))
    ui[sl]=np.minimum(ui[sl],np.interp(np.arange(len(ui[sl]))/R,[0,.115,.38,.92],[1,.30,.40,1]))
band=signal.butter(2,[1100,3800],fs=R,btype='bandpass',output='sos')
guns-=.32*speech*signal.sosfiltfilt(band,guns)
guns*=ui*(1-.245*speech)
# Short low-frequency overloads come from whole rows of trees falling in one frame.
def calm(x,ceiling,ms,look):
    power=envelope(x.mean(1),ms)
    lim=np.minimum(1,ceiling/np.maximum(power,1e-7))
    gain=nd.uniform_filter1d(nd.minimum_filter1d(lim,look*2+1),look*2-1)
    return x*gain[:,None]
bed=calm(bed,.094-.028*speech+.048*(1-ui),105,1440)
rest=bed+fx[:,None]
sfx=calm(rest+guns[:,None],.102-.030*speech+.046*(1-ui),90,1152)
room=np.maximum(0,.856-abs(v))
lim=np.minimum(1,room/np.maximum(np.max(abs(sfx),axis=1),1e-7))
sfx*=nd.uniform_filter1d(nd.minimum_filter1d(lim,577),481)[:,None]
out=base.copy()
out[:N]=v[:,None]+sfx
assert max(abs(guns))>.05 and np.all(np.isfinite(out))
assert np.max(abs(out[:N]))<.88
print('weapons dB',db(rms(guns)),'VO dB',db(rms(v)),'effects dB',db(rms(sfx)))
for lv in range(4):
    vals=[]
    for e in shots:
        if e['level']!=lv:continue
        a=round(e['t']*R)
        s=slice(a,a+round(.09*R))
        vals.append([db(rms(guns[s])),db(rms(guns[s])/rms(rest[s])),db(rms(sfx[s]))])
    print(lv,len(vals),'min,median,max weapon/relative to other SFX/total SFX',np.round(np.percentile(vals,[0,50,100],axis=0),1))
# Keep the corrected picture separate from the pre-mix audio source.
picture=Path('../../US/如何变强_916_Lumberdog_攻略_US_LH_261229.mp4')
if not picture.exists(): picture=src
dst.parent.mkdir(exist_ok=True)
subprocess.run([F,'-nostdin','-v','error','-y','-i',str(picture),'-f','f32le','-ar',str(R),'-ac','2','-i','-','-map','0:v:0','-map','1:a:0','-t',str(len(out)/R),'-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',str(dst)],input=out.astype('<f4').tobytes(),check=True,timeout=75)
def stream(f):
    return hashlib.sha256(subprocess.check_output([F,'-nostdin','-v','error','-i',str(f),'-map','0:v:0','-c:v','copy','-t','46.20','-f','h264','-'],timeout=45)).hexdigest()
new=read(dst)
assert len(new)==len(base) and stream(picture)==stream(dst)
qc=[]
for line in sentences:
    s=slice(round(line['in_video']*R),round(line['out_video']*R))
    def proj(m):return np.dot(m[s].mean(1),v[s])
    qc.append([line['i'],db(proj(new)/proj(base)),db(rms(new[s]-v[s,None])/rms(v[s]))])
print('Sentence/VO difference/SFX below VO dB',np.array(qc))
print('same video, end correlation',np.corrcoef(new[N:,0],base[N:,0])[0,1])
def match(event,offset=0):
    a=round(event['t']*R);s=slice(a,a+round(.08*R))
    ref=guns[s]
    return db(np.dot(new[s].mean(1)-v[s]-rest[s].mean(1),ref)/np.dot(ref,ref))
check=[match(x) for x in shots]
boom=[match(x) for x in hits if x['level']==2]
print('shot & missile projected levels dB',np.percentile(check,[0,50,100]),np.percentile(boom,[0,50,100]))
(root/'stage_qc.json').write_text(json.dumps(dict(sentences=qc,shots=check,missile_hits=boom),indent=2),encoding='utf8')
print(dst.resolve())

