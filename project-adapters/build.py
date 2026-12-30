from pathlib import Path
import base64,json,sys
root=Path(__file__).resolve().parent
def build(cfg,out):
 files={p.stem:p for p in (root/'assets').glob('*.png')}
 for k,t in cfg['trees'].items():
  if t['file']: files[k]=root/t['file']
 for i,w in enumerate(cfg['weapons']):
  for k in ['hand','drop','icon','frame','fullCard']:
   if w[k]:files[k+str(i)]=root/w[k]
 raw={k:'data:image/png;base64,'+base64.b64encode(f.read_bytes()).decode() for k,f in files.items()}
 s=(root/'game.template.html').read_text(encoding='utf8')
 out.write_text(s.replace('GAME_CONFIG',json.dumps(cfg,ensure_ascii=False)).replace('ASSET_DATA',json.dumps(raw)),encoding='utf8')
if __name__=='__main__':
 build(json.loads((root/'config.json').read_text(encoding='utf-8-sig')),root.parent/'森林向上-武器进化试玩.html')
