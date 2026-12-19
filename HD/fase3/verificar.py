from pathlib import Path
from collections import Counter
from hashlib import sha256
import wave,struct,json,re
from PIL import Image,ImageChops
d=Path(__file__).resolve().parent
hd=d/'final-hd'
orig=d/'original'
lab=d.parents[1]/'Laboratorio'
def digest(path):return sha256(path.read_bytes()).hexdigest()
def audio(folder):
 with wave.open(str(folder/'audio.wav')) as w:
  return [w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes(),sha256(w.readframes(w.getnframes())).hexdigest()]
def log(name):
 s=(d/(name+'.log')).read_text(errors='replace')
 last=45001 if name=='base' else 37001 if name in ('sem-bombas-original','final-alt') else 36501
 assert f'"event":"exit","frame":{last}' in s,name
 return s
def audit(name):
 trace=d/name/'auditoria.bin'
 before=d/('antes.bin' if name=='final-hd' else 'variantes.bin')
 # F03 now restores the sprites behind BG3 before drawing the HD HUD.
 # Compare by frame and OAM slot, since the first visible scanline can change.
 def indexed(path):
  result={}
  with path.open('rb') as fp:
   while (r:=fp.read(176)):
    assert len(r)==176
    key=r[:6]
    assert key not in result
    result[key]=r[6:12]+r[14:]
  return result
 old,new=indexed(before),indexed(trace)
 assert all(new.get(key)==row for key,row in old.items()),name
 extra=new.keys()-old.keys()
 for key in extra:
  a,pos,size,stage=struct.unpack_from('<4H',new[key])
  x,y=pos&255,pos>>8
  assert stage==2 and a&511==134 and size==16 and x<=40 and (y<=6 or y>=194),(name,x,y)
 assert len(extra)==(39 if name=='final-hd' else 8)
 first=d/('teste-hd' if name=='final-hd' else 'alternativo')/'auditoria.bin'
 assert digest(first)==digest(trace)
 del old,new
 rows=struct.iter_unpack('<I6H32s128s',trace.read_bytes())
 slots=Counter();miss=Counter();frames=set();patterns=set();stages=set()
 for f,s,a,p,z,h,g,b,r in rows:
  stages.add(g+1)
  if g!=2:continue
  slots[h]+=1;frames.add(f);patterns.add(r)
  if not h:miss[a&511]+=1
 return dict(extras_interface=len(extra),registros_comparados=trace.stat().st_size//176,fases=sorted(stages),quadros=len(frames),intervalo=[min(frames),max(frames)],objetos=slots,
             total=sum(slots.values()),padroes=len(patterns),sem_hd=miss)
log('base')
log('original')
log('sem-bombas-original')
alt=log('final-alt')
run=log('final-hd')
stats={'audio_original':audio(orig),'audio_hd':audio(hd)}
sample=range(24300,36501,50)
states={}
for name in ('wram.bin','oam.bin','vram.bin','cgram.bin','regs.json','info.json','apu.tsv','dma.tsv','ppuw.tsv'):
 states[name]=[n for n in sample if digest(orig/f'f{n}.{name}')!=digest(hd/f'f{n}.{name}')]
stats['divergencias']=states
stats['pares']=len(sample)
stats['original_alterados']=[n for n in sample if digest(orig/f'frame_{n:06}.png')!=digest(d/'base'/f'frame_{n:06}.png')]
stats['pares_alternativos']=0
for n in range(24500,37001,250):
 for folder,size in ((d/'sem-bombas-original',(256,224)),(d/'final-alt',(512,448))):
  with Image.open(folder/f'frame_{n:06}.png') as im:
   assert im.size==size
   im.verify()
 stats['pares_alternativos']+=1
stats['fase_final']=(hd/'f36500.wram.bin').read_bytes()[0x1c7f]+1
for n in sample:
 for folder,size in ((orig,(256,224)),(hd,(512,448))):
  with Image.open(folder/f'frame_{n:06}.png') as im:
   assert im.size==size
   im.verify()
stats['fase1_alterados']=[n for n in range(1800,10500,50) if digest(hd/f'frame_{n:06}.png')!=digest(d.parent/'fase1/teste-hd'/f'frame_{n:06}.png')]
stats['fase2_alterados']=[n for n in range(10500,24651,50) if digest(hd/f'frame_{n:06}.png')!=digest(d.parent/'fase2/teste-hd'/f'frame_{n:06}.png')]
assert not stats['fase2_alterados']
stats['camadas']={k:int(v) for k,v in re.findall(r'\[F03\] (\w+)=(\d+)',run)}
stats['unidades']=Counter()
for k,v in re.findall(r'\[UNIT\] (\d+)=(\d+)',run+'\n'+alt):
 if int(k)>28:stats['unidades'][k]+=int(v)
stats['principal']=audit('final-hd')
stats['final-alt']=audit('final-alt')
stats['laboratorio']=[]
for n in range(1,10):
 with Image.open(lab/f'fase3/Original{n}-64.png') as a,Image.open(lab/f'fase3/HD{n}-64.png') as b:
  if ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox():stats['laboratorio'].append(n)
stats['executavel']=digest(d.parent/'RaidenTradSNESRecomp.exe')
for directory in (lab,lab/'fase2',lab/'fase3'):
 assert digest(directory/'RaidenTradSNESRecomp.exe')==stats['executavel']
 for f in (d.parent/'pack').iterdir():
  if f.suffix in ('.png','.txt','.bin'):assert digest(f)==digest(directory/'pack'/f.name),f
report=json.dumps(stats,indent=2)
print(report)
(d/'resultados.json').write_text(report)
assert stats['audio_original']==stats['audio_hd'] and not any(states.values())
assert not stats['fase1_alterados'] and not stats['original_alterados'] and stats['fase_final']==4
assert len(stats['camadas'])==12 and min(stats['camadas'].values())>0
assert len(stats['unidades'])==9 and min(stats['unidades'].values())>0
assert len(stats['laboratorio'])==9
for key in ('principal','final-alt'):
 assert not stats[key]['sem_hd'] and stats[key]['quadros']>10000
