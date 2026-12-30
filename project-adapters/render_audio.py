from pathlib import Path
import subprocess,base64,json,io,math,random,wave,struct,imageio_ffmpeg as ff
from PIL import Image
from playwright.sync_api import sync_playwright
root=Path(__file__).parent; out=root.parent
video=out/'film_up/合成输入/森林向上-无旁白音效版-画面.mp4'; final=out/'森林向上-无旁白音效版.mp4'; wav=root/'sfx_aligned.wav'; events_path=root/'audio_timecodes.json'
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page(offline=True);page.goto((out/'森林向上-武器进化试玩.html').resolve().as_uri()+'#render');page.wait_for_function('ready')
 proc=subprocess.Popen([ff.get_ffmpeg_exe(),'-loglevel','error','-y','-f','image2pipe','-framerate','24','-i','-','-an','-c:v','libx264','-crf','15','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',str(video)],stdin=subprocess.PIPE)
 for i in range(1012):
  d=page.evaluate('''i=>{while(time+0.001<i/24)update(1/48);paint();return cv.toDataURL('image/jpeg',.975).split(',')[1]}''',i)
  proc.stdin.write(base64.b64decode(d))
 events=page.evaluate('audioEvents')
 proc.stdin.close();assert proc.wait()==0;b.close()
for e in events:e['t']=round(float(e['t']),4)
events_path.write_text(json.dumps({'duration':42.17,'events':events,'voice_cues':[{'start':0,'end':42.17,'note':'待补旁白文案与配音，按此时间轴配音'}]},ensure_ascii=False,indent=2),encoding='utf8')
SR=48000;N=math.ceil(42.17*SR);mix=[0.0]*N
random.seed(7)
def add(t,dur,fn,gain=1.0):
 st=max(0,int(t*SR));n=min(int(dur*SR),N-st)
 for j in range(n):
  u=j/SR;mix[st+j]+=fn(u,dur)*gain

def tone(f0,f1,dur,kind='sine'):
 def fn(u,d):
  x=u/d;f=f0+(f1-f0)*x;env=(min(1,x/.015)*min(1,(1-x)/.12))**.65
  return math.sin(2*math.pi*(f0*u+(f1-f0)*u*x/2))*env
 return fn
def noise(d):
 def fn(u,_):return (random.random()*2-1)*(min(1,u/.004)*min(1,(1-u/d)/.08))**.6
 return fn
for e in events:
 t=e['t'];typ=e['type'];lv=e.get('level',0)
 if typ=='shot':
  if lv==0:add(t,.11,tone(640,210,.11),.18); add(t,.035,noise(.035),.05)
  elif lv==1:
   for off in (0,.025,.05):add(t+off,.13,tone(820,180,.13),.11)
  elif lv==2:add(t,.26,tone(180,70,.26),.2);add(t,.08,noise(.08),.06)
  else:add(t,.22,tone(1400,500,.22),.16)
 elif typ=='hit':add(t,.07,tone(1700,550,.07),.12)
 elif typ=='tree_drop':add(t,.42,tone(180,52,.42),.2);add(t,.12,noise(.12),.08)
 elif typ in ('coin_pick','gem_pick'):add(t,.16,tone(850+(e.get('icon',0)*70),1500,.16),.14)
 elif typ=='weapon_pull':add(t,.22,tone(300,950,.22),.09)
 elif typ=='weapon_pick':add(t,.2,tone(520,1250,.2),.13)
 elif typ=='upgrade':
  add(t,.55,tone(220,880,.55),.18);add(t+.08,.45,tone(1100,1650,.45),.12)
# subtle final reveal cue tied to last upgrade
mx=max((e['t'] for e in events if e['type']=='upgrade'),default=34.25);add(mx+.82,.75,tone(420,1250,.75),.14)
peak=max(1.0,max(abs(v) for v in mix));scale=.78/peak
with wave.open(str(wav),'wb') as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR)
 frames=bytearray()
 for v in mix:
  q=max(-1,min(1,v*scale));frames+=struct.pack('<hh',int(q*32767),int(q*32767*.92))
 w.writeframes(frames)
subprocess.run([ff.get_ffmpeg_exe(),'-loglevel','error','-y','-i',str(video),'-i',str(wav),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',str(final)],check=True)
print('events',len(events),'final',final)
