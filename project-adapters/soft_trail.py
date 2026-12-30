from pathlib import Path
root=Path(__file__).parent
f=root/'game.template.html'
s=f.read_text(encoding='utf8')
assert 'tail(b.px' in s
(root/'before_soft_trail.html').write_text(s,encoding='utf8')
s=s.replace('function tail(','''const mistSprites=new Map()
function softTrail(b,color,density){
 if(!b.flight)return
 const u=clamp(b.flight/.36),p=u**1.65,dx=dog.x-b.tx,dy=dog.y-13-b.ty
 const bend=30*(b.seed-.5),speed=hypot(dx+Math.PI*bend*cos(Math.PI*p),dy-63*cos(Math.PI*p))
 const length=Math.min(p,.32,46/Math.max(1,speed))
 if(length*speed<3)return
 if(!mistSprites.has(color)){
  const tile=document.createElement('canvas');tile.width=tile.height=64
  const ctx=tile.getContext('2d'),g=ctx.createRadialGradient(32,32,0,32,32,32)
  g.addColorStop(0,'#fffde8');g.addColorStop(.19,color+'cc')
  g.addColorStop(.48,color+'5a');g.addColorStop(.78,color+'11');g.addColorStop(1,color+'00')
  ctx.fillStyle=g;ctx.fillRect(0,0,64,64);mistSprites.set(color,tile)
 }
 const tile=mistSprites.get(color),strength=clamp(length*speed/32)*clamp((1-u)/.16)*density
 c.save();c.globalCompositeOperation='screen'
 for(let i=0;i<21;i++){
  const t=i/21,q=p-length*t,arc=sin(Math.PI*q)
  const x=b.tx+dx*q+bend*arc,y=b.ty+dy*q-20*arc,r=(b.icon?11:10)*(1-.32*t)
  c.globalAlpha=.21*strength*(1-t)**1.45
  c.drawImage(tile,x-r,y-r,r*2,r*2)
 }
 c.restore()
}
function tail(''')
s=s.replace(' for(let b of loot){\n  let size',''' const density=1/(1+.033*Math.max(0,loot.filter(b=>b.flight).length-5))
 for(let b of loot){
  let size''').replace('tail(b.px,b.py,b.tx,b.ty,b.flight,col,5)','softTrail(b,col,density)')
assert 'const density=' in s
f.write_text(s,encoding='utf8')
s=(root/'combat_preview.py').read_text(encoding='utf-8-sig').replace('射击与吸附','柔光拖尾').replace('combat.jpg','soft.jpg').replace('4,14,210,227,247,378,460,505,532,681,764,786,804,820,963','230,233,235,237,239,378,522,526,681,799,801,804,806,809,820')
(root/'soft_preview.py').write_text(s,encoding='utf8')
