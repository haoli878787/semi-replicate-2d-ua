import cv2,numpy as np,subprocess,imageio_ffmpeg as ff
F=ff.get_ffmpeg_exe()
R=48000;N=2024000
def read(f):
 return np.frombuffer(subprocess.check_output([F,'-v','error','-i',f,'-ar','48000','-ac','2','-f','f32le','-']),np.float32).reshape(-1,2)
end='film_up/us_end_src.mp4'
dest='森林向上-US英文振屏结束页版.mp4'
x=read('film_up/合成输入/森林向上-英文字幕分区版.mp4')[:N].copy()
y=read(end)
rng=np.random.default_rng(301)
for t,g in [(10.56667,.95),(22.53333,.68),(23.73333,1.05),(34.3,1.2)]:
 i=round(t*R);u=np.arange(round(.58*R))/R
 noise=rng.normal(size=len(u))
 bass=np.sin(6.283185*(53*u+6*(1-np.exp(-u*28))))*np.exp(-10*u)
 slam=np.sin(6.283185*(142*u+2*(1-np.exp(-u*55))))*np.exp(-24*u)
 snap=np.convolve(noise,np.ones(7)/7,'same')*np.exp(-42*u)
 hit=(.33*bass+.19*slam+.39*snap)*np.minimum(1,u/.002)*g
 for ch in range(2):
  rush=np.convolve(rng.normal(size=7200),np.ones(28)/28,'same')*np.sin(np.linspace(0,np.pi,7200))**2
  x[i-5800:i+1400,ch]+=.32*g*rush
  x[i:i+len(hit),ch]+=hit
x[-480:]*=np.linspace(1,0,480)[:,None]
mix=np.vstack([x,y])
subprocess.run([F,'-v','error','-y','-i','film_up/impact_us.mp4','-i',end,'-f','f32le','-ar','48000','-ac','2','-i','-','-filter_complex','[0:v][1:v]concat=n=2:v=1:a=0[v]','-map','[v]','-map','2:a','-af','alimiter=limit=0.84:level=false:latency=true','-c:v','libx264','-preset','veryfast','-crf','15','-r','30','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',dest],input=mix.astype('f').tobytes(),check=True)
z=read(dest)[N:N+192000]
print('end rms, rendered, correlation',np.std(y),np.std(z),np.corrcoef(y[:len(z),0],z[:,0])[0,1])
cap=cv2.VideoCapture(dest);print(cap.get(7));imgs=[]
for i in [322,680,717,1035,1264,1265,1310,1384]:
 cap.set(1,i);ok,m=cap.read();assert ok;imgs.append(cv2.resize(m,(198,352),interpolation=cv2.INTER_AREA))
cv2.imwrite('film_up/us_check.jpg',np.vstack([np.hstack(imgs[:4]),np.hstack(imgs[4:])]))
