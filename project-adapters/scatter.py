from playwright.sync_api import sync_playwright
import subprocess,sys,base64,imageio_ffmpeg as ff
from pathlib import Path
from PIL import Image
import io
test='test' in sys.argv
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome')
 page=b.new_page(offline=True)
 page.on('pageerror',lambda e:print(e))
 page.goto(Path('森林向上-武器进化试玩.html').resolve().as_uri()+'#render')
 page.wait_for_function('ready',timeout=3000)
 if not test:
  proc=subprocess.Popen([ff.get_ffmpeg_exe(),'-loglevel','error','-y','-f','image2pipe','-framerate','24','-i','-','-i','../../素材/参考视频/2.mp4','-map','0:v','-map','1:a','-c:v','libx264','-crf','15','-preset','veryfast','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart','森林向上-错落密林预览.mp4'],stdin=subprocess.PIPE)
 sheet=Image.new('RGB',(900,960))
 j=0
 for i in range(1012):
  show=i in [0,151,227,327,378,440,477,505,532,551,610,686,804,910,970]
  if test and not show:continue
  d=page.evaluate("""i=>{while(time+0.001<i/24)update(1/48);paint();return cv.toDataURL('image/jpeg',.975).split(',')[1]}""",i)
  data=base64.b64decode(d)
  if not test:proc.stdin.write(data)
  if show:
   sheet.paste(Image.open(io.BytesIO(data)).resize((180,320)),(j%5*180,j//5*320));j+=1
   print(i,page.evaluate('[level,!!prize,!!card,money[0]]'),flush=True)
 sheet.save('film_up/upgrades.jpg')
 if not test:proc.stdin.close();assert proc.wait()==0
 b.close()


