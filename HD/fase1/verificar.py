from pathlib import Path
from collections import Counter
from hashlib import sha256
import json,struct,wave,sys
from PIL import Image
d=Path(__file__).resolve().parent
orig=d/'teste-original'; hd=d/'teste-hd'
def hash_file(f):return sha256(f.read_bytes()).hexdigest()
stats={}
for k in ['wram.bin','oam.bin','vram.bin','cgram.bin','regs.json','info.json']:
 same=0;different=[]
 for i in range(2300,11001,50):
  f=f'f{i}.{k}'
  if hash_file(orig/f)==hash_file(hd/f):same+=1
  else:different.append(i)
 stats[k]=[same,len(different)]
for sub in ('original','hd'):
 log=(d/f'teste-{sub}.log').read_text(errors='replace')
 assert '"event":"exit","frame":11001' in log
 with wave.open(str(d/f'teste-{sub}'/'audio.wav')) as w:
  stats['audio_'+sub]=[w.getframerate(),w.getnframes(),sha256(w.readframes(w.getnframes())).hexdigest()]
 for i in range(1800,11001,50):
  name=f'frame_{i:06}.png'
  with Image.open(d/f'teste-{sub}'/name) as image:
   assert image.size==((256,224) if sub=='original' else (512,448))
   image.verify()
stats['pares']=185
stats['originais_preservados']=sum(hash_file(orig/f'frame_{i:06}.png')==hash_file(d/'base'/f'frame_{i:06}.png') for i in range(1800,11001,50))
stats['fase_final']=(hd/'f11000.wram.bin').read_bytes()[0x1c7f]+1
counts=Counter();miss=Counter();frames=set();covered=set()
for f,slot,a,xy,size,kind,stage,col,raw in struct.iter_unpack('<I6H32s128s',(hd/'auditoria.bin').read_bytes()):
 if stage:continue
 frames.add(f);counts[kind]+=1
 if kind==0:miss[a&511]+=1
 else:covered.add(raw)
stats['objetos']={'frames':len(frames),'padroes':len(covered),'slots':counts,'faltas':miss}
extra=set();faltas=Counter();alt_frames=set();unidades=Counter()
assert '"event":"exit","frame":11001' in (d/'sem-bombas.log').read_text(errors='replace')
for f,slot,a,xy,size,kind,stage,col,raw in struct.iter_unpack('<I6H32s128s',(d/'sem-bombas/auditoria.bin').read_bytes()):
 if stage:continue
 alt_frames.add(f);unidades[kind]+=1
 if not kind:faltas[a&511]+=1
 else:extra.add(raw)
stats['sem_bombas']={'frames':len(alt_frames),'padroes':len(extra),'slots':unidades,'faltas':faltas}
stats['padroes_distintos']=len(extra|covered)
stats['executavel']=hash_file(d.parent/'RaidenTradSNESRecomp.exe')
lab=d.parents[1]/'Laboratorio'
assert stats['executavel']==hash_file(lab/'RaidenTradSNESRecomp.exe')
for asset in (d.parent/'pack').iterdir():
 if asset.is_file() and asset.suffix in ('.bin','.png','.txt'):
  assert hash_file(asset)==hash_file(lab/'pack'/asset.name),asset
print(json.dumps(stats,indent=2))
(d/'resultados.json').write_text(json.dumps(stats,indent=2))
assert all(stats[k]==[175,0] for k in ('wram.bin','vram.bin','oam.bin','cgram.bin','regs.json','info.json'))
assert stats['fase_final']==2 and stats['originais_preservados']==185
assert stats['audio_original']==stats['audio_hd']
assert not miss and len(frames)>8000
assert not faltas and len(alt_frames)>8000 and extra-covered
