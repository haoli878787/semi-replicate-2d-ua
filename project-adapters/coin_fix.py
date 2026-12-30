from pathlib import Path
import subprocess,sys,cv2,numpy as np,imageio_ffmpeg as ff
r=Path('film_up')
p=r/'game.template.html'
s=p.read_text(encoding='utf-8-sig')
if 'icon(0,0,26)' in s:
 (r/'before_coin_fix.html').write_text(s,encoding='utf8')
 p.write_text(s.replace('icon(0,0,26)','icon(0,0,0,26)').replace('if(!movie||time<39){','{'),encoding='utf8')
subprocess.run([sys.executable,str(r/'build.py')],check=True)
src=(r/'render_audio.py').read_text(encoding='utf-8-sig').split('for e in events:')[0].replace('film_up/合成输入/森林向上-无旁白音效版-画面.mp4','film_up/coin_video.mp4')
exec(src)
samples=[]
for prefix in ['参考底轨无旁白强化版','无旁白音效强化版']:
 old='film_up/合成输入/森林向上-'+prefix+'.mp4'
 new=old.replace('.mp4','-金币修复.mp4')
 subprocess.run([ff.get_ffmpeg_exe(),'-v','error','-y','-i',str(video),'-i',old,'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',new],check=True)
 def track(name):return subprocess.check_output([ff.get_ffmpeg_exe(),'-v','error','-i',name,'-map','0:a','-c','copy','-f','adts','-'])
 assert track(old)==track(new)
 cap=cv2.VideoCapture(new)
 for i in [0,378,960,1011]:
  cap.set(1,i)
  ok,m=cap.read();assert ok
  samples.append(m[24:140,450:])
 cap.release()
print('audio matches')
cv2.imwrite('film_up/coin_verified.png',np.vstack(samples[:4]))
