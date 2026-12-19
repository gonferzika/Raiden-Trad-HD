from pathlib import Path
import csv,json,hashlib,struct
from estudar_fx import decode,d,rows
import numpy as np
from PIL import Image
dest=Path('HD/efeitos')
out=[]
def add(group,key,style,a=0,b=0):
 if not any(o[1]==key for o in out):out.append((group,key,style,a,b))
for r in rows:
 t=int(r['tile'])+256*(int(r['atributos'])&1)
 pal=(int(r['atributos'])>>1)&7
 k=r['id']
 if pal!=2 and not(t==32 and pal==3):continue
 style={32:'burst',34:'burst',40:'flash',42:'rocket',44:'diagonal',46:'horizontal',64:'heavy',66:'orb',78:'bomb',138:'spark'}.get(t)
 if k in ['023ae0fb62402b77','16cf0da25fc18970']:style='laser' if pal==3 else 'beam'
 if k=='8102c82be465c446':style='wave'
 if style:add('objetos',k,style)
 if 448<=t<=494 and t%32<16:
  add('objetos',k,'fire'+str(t%16//4),t%4//2,(t-448)//32)
g=json.loads(Path('Graficos/dados/F01_003000.json').read_text())
for i,(k,v) in enumerate(g['mapas']['BG3']['celulas']):
 if k and (v>>10)&7==1 and 1<=v&1023<=87:
  add('blocos',k,'nova',i%32,i//32)
def missing():
 tiles,pals=decode(3)
 v=(d/'etapa3.vram.bin').read_bytes()
 pal=(d/'etapa3.cgram.bin').read_bytes()[320:352]
 for t,style in [(46,'horizontal'),(138,'spark')]:
  ids=[t,t+1,t+16,t+17]
  raw=b''.join(v[49152+i*32:49184+i*32] for i in ids)
  pix=tiles[ids].reshape(2,2,8,8).transpose(0,2,1,3).reshape(16,16)
  a=np.zeros((16,16,4),'u1')
  a[:,:,:3]=pals[2][pix];a[:,:,3]=(pix!=0)*255;a[pix==0]=0
  key=hashlib.sha256(a.tobytes()).hexdigest()[:16]
  Image.fromarray(a).save('Graficos/objetos/'+key+'.png')
  add('objetos',key,style)
  yield struct.pack('<16s4B32s128s',key.encode(),16,0,0,0,pal,raw)
extra=b''.join(missing())
(dest/'extra.bin').write_bytes(extra)
base=(dest/'base.bin').read_bytes()
for group,k,*_ in out: assert k.encode() in base+extra,k
(dest/'efeitos.txt').write_text(''.join('%s %s %s %s %s\n'%r for r in out))
print(len(out))
