from pathlib import Path
from collections import Counter
from hashlib import sha256
import wave,struct,json,re
from PIL import Image,ImageChops
d=Path(__file__).resolve().parent
hd=d/'teste-hd'
orig=d/'original'
lab=d.parents[1]/'Laboratorio'
def digest(path):return sha256(path.read_bytes()).hexdigest()
def audio(folder):
 with wave.open(str(folder/'audio.wav')) as w:
  return [w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes(),sha256(w.readframes(w.getnframes())).hexdigest()]
def log(name):
 s=(d/(name+'.log')).read_text(errors='replace')
 assert '"event":"exit","frame":25001' in s,name
 return s
def audit(name):
 trace=d/name/'auditoria.bin'
 before=d/('antes.bin' if name=='teste-hd' else 'variantes.bin')
 # Compare all slots including order, palette and planes. Bytes 12-13 describe
 # the HD replacement itself, the only field expected to change.
 with before.open('rb') as a,trace.open('rb') as b:
  while True:
   old,new=a.read(176*8192),b.read(176*8192)
   assert len(old)==len(new),name
   if not old:break
   assert all(old[k:k+12]==new[k:k+12] and old[k+14:k+176]==new[k+14:k+176] for k in range(0,len(old),176)),name
 rows=struct.iter_unpack('<I6H32s128s',trace.read_bytes())
 slots=Counter();miss=Counter();frames=set();patterns=set();stages=set()
 for f,s,a,p,z,h,g,b,r in rows:
  stages.add(g+1)
  if g!=1:continue
  slots[h]+=1;frames.add(f);patterns.add(r)
  if not h:miss[a&511]+=1
 return dict(registros_comparados=trace.stat().st_size//176,fases=sorted(stages),quadros=len(frames),intervalo=[min(frames),max(frames)],objetos=slots,
             total=sum(slots.values()),padroes=len(patterns),sem_hd=miss)
log('base')
log('original')
log('sem-bombas-original')
alt=log('alternativo')
run=log('teste-hd')
stats={'audio_original':audio(orig),'audio_hd':audio(hd)}
sample=range(10200,25001,50)
states={}
for name in ('wram.bin','oam.bin','vram.bin','cgram.bin','regs.json','info.json','apu.tsv','dma.tsv','ppuw.tsv'):
 states[name]=[n for n in sample if digest(orig/f'f{n}.{name}')!=digest(hd/f'f{n}.{name}')]
stats['divergencias']=states
stats['pares']=len(sample)
stats['original_alterados']=[n for n in sample if digest(orig/f'frame_{n:06}.png')!=digest(d/'base'/f'frame_{n:06}.png')]
stats['pares_alternativos']=0
for n in range(10500,25001,250):
 for folder,size in ((d/'sem-bombas-original',(256,224)),(d/'alternativo',(512,448))):
  with Image.open(folder/f'frame_{n:06}.png') as im:
   assert im.size==size
   im.verify()
 stats['pares_alternativos']+=1
stats['fase_final']=(hd/'f25000.wram.bin').read_bytes()[0x1c7f]+1
for n in sample:
 for folder,size in ((orig,(256,224)),(hd,(512,448))):
  with Image.open(folder/f'frame_{n:06}.png') as im:
   assert im.size==size
   im.verify()
stats['fase1_alterados']=[n for n in range(1800,10500,50) if digest(hd/f'frame_{n:06}.png')!=digest(d.parent/'fase1/teste-hd'/f'frame_{n:06}.png')]
stats['camadas']={k:int(v) for k,v in re.findall(r'\[F02\] (\w+)=(\d+)',run)}
stats['unidades']=Counter()
for k,v in re.findall(r'\[UNIT\] (\d+)=(\d+)',run+'\n'+alt):
 if int(k)>16:stats['unidades'][k]+=int(v)
stats['principal']=audit('teste-hd')
stats['alternativo']=audit('alternativo')
stats['laboratorio']=[]
for n in range(1,10):
 with Image.open(lab/f'fase2/Original{n}-64.png') as a,Image.open(lab/f'fase2/HD{n}-64.png') as b:
  if ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox():stats['laboratorio'].append(n)
stats['executavel']=digest(d.parent/'RaidenTradSNESRecomp.exe')
for directory in (lab,lab/'fase2'):
 assert digest(directory/'RaidenTradSNESRecomp.exe')==stats['executavel']
 for f in (d.parent/'pack').iterdir():
  if f.suffix in ('.png','.txt','.bin'):assert digest(f)==digest(directory/'pack'/f.name),f
report=json.dumps(stats,indent=2)
print(report)
(d/'resultados.json').write_text(report)
assert stats['audio_original']==stats['audio_hd'] and not any(states.values())
assert not stats['fase1_alterados'] and not stats['original_alterados'] and stats['fase_final']==3
assert len(stats['camadas'])==12 and min(stats['camadas'].values())>0
assert len(stats['unidades'])==12 and min(stats['unidades'].values())>0
assert len(stats['laboratorio'])==9
for key in ('principal','alternativo'):
 assert not stats[key]['sem_hd'] and stats[key]['quadros']>10000
