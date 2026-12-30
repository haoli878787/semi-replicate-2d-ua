from pathlib import Path
import json,math,random,wave,struct,subprocess,imageio_ffmpeg as ff
root=Path('film_up');out=Path('.')
events=json.loads((root/'audio_timecodes.json').read_text(encoding='utf8'))['events']
SR=48000;D=42.17;N=math.ceil(D*SR);mix=[0.0]*N;random.seed(20261229)
focus=[]
for e in events:
 if e['type']=='tree_drop':focus.append((e['t']-.08,e['t']+.85))
 if e['type']=='upgrade':focus.append((e['t']-.12,e['t']+2.1))
 if e['type']=='weapon_pick':focus.append((e['t']-.08,e['t']+.34))
# merge focus windows
focus.sort();merged=[]
for a,b in focus:
 if merged and a<=merged[-1][1]:merged[-1]=(merged[-1][0],max(merged[-1][1],b))
 else:merged.append((a,b))
def duck(t,typ):
 if typ in ('shot','hit'):
  for a,b in merged:
   if a<=t<=b:return .18 if any(t>=x and t<=y for x,y in focus if x<=t<=y) else .28
 return 1.0
def add(t,dur,fn,gain=1,typ=''):
 st=max(0,int(t*SR));n=min(int(dur*SR),N-st);gain*=duck(t,typ)
 for j in range(n):mix[st+j]+=fn(j/SR,dur)*gain
def env(x,att=.01,rel=.25):return min(1,x/att)*min(1,(1-x)/rel)
def sine(f0,f1):
 def fn(x,d):
  z=x/d;return math.sin(2*math.pi*(f0*x+(f1-f0)*x*z/2))*env(z*d,.006,.18)
 return fn
def burst():
 def fn(x,d):return (random.random()*2-1)*env(x,.002,.09)
 return fn
def click():
 def fn(x,d):return math.sin(2*math.pi*3200*x)*env(x,.001,.025)
 return fn
def thud():
 def fn(x,d):return (math.sin(2*math.pi*88*x)+.45*math.sin(2*math.pi*145*x))*(env(x,.008,.22))
 return fn
for e in events:
 t=e['t'];typ=e['type'];lv=e.get('level',0)
 if typ=='shot':
  if lv==0:
   add(t,.09,click(),.20,typ);add(t,.16,sine(900,260),.15,typ);add(t,.055,burst(),.07,typ)
  elif lv==1:
   for q in (0,.022,.045):add(t+q,.075,click(),.14,typ);add(t+q,.14,sine(1150,260),.11,typ)
  elif lv==2:add(t,.24,sine(220,72),.21,typ);add(t,.09,burst(),.11,typ);add(t,.12,sine(1700,640),.06,typ)
  else:add(t,.19,sine(1750,500),.15,typ);add(t,.06,click(),.10,typ)
 elif typ=='hit':
  add(t,.13,thud(),.20,typ);add(t,.08,burst(),.12,typ);add(t,.12,sine(1450,430),.11,typ)
 elif typ=='tree_drop':
  add(t-.03,.12,click(),.18);add(t,.45,thud(),.33);add(t,.32,burst(),.20);add(t+.08,.36,sine(260,58),.16)
 elif typ=='coin_pick':add(t,.16,click(),.10);add(t,.19,sine(980,1750),.17)
 elif typ=='gem_pick':add(t,.22,sine(660,1850),.17);add(t+.03,.08,click(),.10)
 elif typ=='weapon_pull':add(t,.23,sine(280,720),.10);add(t,.15,burst(),.04)
 elif typ=='weapon_pick':add(t,.19,sine(560,1480),.18);add(t+.04,.12,click(),.12)
 elif typ=='upgrade':
  add(t,.52,sine(190,690),.22);add(t+.08,.5,sine(880,1500),.18);add(t+.18,.48,sine(1320,2050),.13);add(t+.02,.12,burst(),.08)
# subtle final reveal after last upgrade
last=max(e['t'] for e in events if e['type']=='upgrade');add(last+.86,.7,sine(360,1280),.14);add(last+1.0,.18,click(),.10)
# soft saturation and stereo
peak=max(abs(x) for x in mix) or 1
scale=.86/peak
with wave.open(str(root/'sfx_aligned_v2.wav'),'wb') as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);buf=bytearray()
 for x in mix:
  y=math.tanh(x*scale*1.25)/math.tanh(1.25);buf+=struct.pack('<hh',int(y*32767),int(y*.94*32767))
 w.writeframes(buf)
subprocess.run([ff.get_ffmpeg_exe(),'-loglevel','error','-y','-i','film_up/合成输入/森林向上-无旁白音效版-画面.mp4','-i',str(root/'sfx_aligned_v2.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','film_up/合成输入/森林向上-无旁白音效强化版.mp4'],check=True)
# store focus windows for later voice mixing
data=json.loads((root/'audio_timecodes.json').read_text(encoding='utf8'));data['focus_duck_windows']=merged;data['sound_design']='v2 layered impact/drop/pickup with background shot ducking';(root/'audio_timecodes.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print('events',len(events),'focus',merged)





