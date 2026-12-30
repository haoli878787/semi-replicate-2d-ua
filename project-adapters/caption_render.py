from pathlib import Path
import subprocess,sys,json
r=Path('film_up')
f=r/'game.template.html'
s=f.read_text(encoding='utf-8-sig')
if 'if(coins>hudCoinsPrev)' in s:
 (r/'before_center.html').write_text(s,encoding='utf8')
 a=s.index(' if(coins>hudCoinsPrev)');b=s.index(' overlay();',a)
 s=s[:a]+""" if(coins>hudCoinsPrev&&hudCoinsPrev>0&&time-hudCoinHit>.39)hudCoinHit=time
 hudCoinsPrev=coins
 const u=clamp((time-hudCoinHit)/.39)
 const lift=sin(2*Math.PI*u)*(1-u)**2
 const zoom=1+.18*lift
 c.save();box(244,25,108,33,10,'rgba(36,27,21,.47)')
 c.save();c.translate(263,41.5);c.scale(1+.06*lift,1+.06*lift);icon(0,0,0,26);c.restore()
 c.translate(312,41.5);c.scale(zoom,zoom)
 c.font='900 17px Arial';c.fillStyle='white';c.textAlign='center';c.textBaseline='alphabetic'
 c.shadowColor='#211608af';c.shadowBlur=3;c.shadowOffsetY=2
 const text=coins.toLocaleString('en-US')
 c.fillText(text,0,c.measureText('0').actualBoundingBoxAscent/2,60)
 c.restore()
 }
 """+s[b:]
 f.write_text(s,encoding='utf8')
subprocess.run([sys.executable,'film_up/build.py'],check=True)
lines=json.loads((r/'voice_en.json').read_text())
cuts=[[(1.49,5)],[(5.91,4)],[(8.91,6)],[(12.41,4)],[(16.96,5)],[],[],[(26.91,8)],[(30.34,5)],[],[(36.43,6)],[]]
cues=[]
for l,parts in zip(lines,cuts):
 words=l['text'].split();a=l['in_video'];k=0
 for b,j in parts+[(l['out_video'],len(words))]:
  w=words[k:j];k=j
  if len(' '.join(w))>26:
   n=min(range(1,len(w)),key=lambda i:abs(len(' '.join(w[:i]))-len(' '.join(w[i:]))))
   v=[' '.join(w[:n]),' '.join(w[n:])]
  else:v=[' '.join(w)]
  cues.append([a,b,v]);a=b
def ts(t):return f'00:00:{t:06.3f}'.replace('.',',')
Path('../../素材/字幕/森林向上-英文精剪.srt').write_text(''.join(str(i+1)+'\n'+ts(a)+' --> '+ts(b)+'\n'+'\n'.join(v)+'\n\n' for i,(a,b,v) in enumerate(cues)),encoding='utf-8-sig')
js="""subs=>{window.caption=()=>{let cue=subs.find(([a,b])=>time>=a&&time<b);if(!cue)return
 c.save();c.setTransform(2,0,0,2,0,0);c.font='900 21px "Arial Black",Arial';c.textAlign='center';c.textBaseline='middle';c.lineJoin='round'
 let lines=cue[2]
 lines.forEach((line,i)=>{let y=(card?573:453)+26*i-(lines.length-1)*13
 c.lineWidth=5;c.strokeStyle='#281911';c.strokeText(line,180,y+1,318);c.strokeText(line,180,y,318)
 c.fillStyle=/golden tree|million|gun!|shotgun|power!|merge|missile gun/i.test(line)?'#ffe363':'white';c.fillText(line,180,y,318)})
 c.restore()}}"""
src=(r/'render_audio.py').read_text(encoding='utf-8-sig').split('for e in events:')[0].replace('film_up/合成输入/森林向上-无旁白音效版-画面.mp4','film_up/en_cc_position.mp4').replace(' proc=subprocess',' page.evaluate(js,cues)\n proc=subprocess').replace('paint();return','paint();caption();return')
exec(src)

