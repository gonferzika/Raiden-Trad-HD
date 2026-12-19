"""Decodifica os dados binários de Raiden Trad USA, sem alterar a ROM."""
from pathlib import Path
from collections import defaultdict, Counter
import numpy as np
import hashlib,json,csv
from PIL import Image
root=Path(__file__).resolve().parent
out=root/'Graficos'
rom=(root/'rom/raiden.sfc').read_bytes()
assert hashlib.sha256(rom).hexdigest()=='5fd7666e509f9d3cf1fd6b209dc22f2f3848f74eae7b83239d1090e031fc6df2'
run=root/'build/campanha-20261216-210224'
for sub in ['objetos','mapas','blocos','cenas','naves','dados']: (out/sub).mkdir(exist_ok=True,parents=True)
index=defaultdict(list)
for pos in range(0,len(rom),16):index[rom[pos:pos+16]].append(pos)
cache={}
def source(data):
 if data not in cache:
  offsets=[p for p in index[data[:16]] if rom[p:p+len(data)]==data]
  if not offsets:
   p=rom.find(data)
   if p>=0:offsets=[p]
  cache[data]=offsets
 return cache[data]
def ident(arr):return hashlib.sha256(arr.tobytes()).hexdigest()[:16]
def save(a,path):Image.fromarray(a).save(out/(path+'.png'))
def table(name,fields,values):
 with (out/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f,delimiter=';');w.writerow(fields.split());w.writerows(values)
def decode(raw,bpp):
 bits=np.unpackbits(np.frombuffer(raw,dtype='u1')).reshape(-1,bpp//2,8,2,8).transpose(0,2,4,1,3).reshape(-1,8,8,bpp)
 return (bits @ (1<<np.arange(bpp))).astype('u1')
objects={};blocks={};uses=[];stats=[];ships={};bgcounts=Counter();records=[]
for n in range(3,111):
 def read(s):return (run/f'etapa{n}.{s}').read_bytes()
 regs=json.loads(read('regs.json'))
 assert regs['bgmode']==9 and regs['obsel']==3 and regs['bg_tile_adr']==1024
 stage=read('wram.bin')[0x1c7f]+1
 tag=f'F{stage:02}_{n:03}000' if stage<=8 else f'Final_{n:03}000'
 vr=read('vram.bin');oam=read('oam.bin')
 pal=np.frombuffer(read('cgram.bin'),'<u2')
 colors=(pal[:,None]>>np.array([0,5,10]))&31
 rgba=np.column_stack(((colors<<3)|(colors>>2),np.full(256,255))).astype('u1')
 d={4:decode(vr,4),2:decode(vr,2)}
 local={}
 meta={'regs':{k:regs[k] for k in ['bgmode','bgsc','bg_tile_adr','hscroll','vscroll','tm']},'paleta':rgba.tolist(),'mapas':{}}
 def tile(addr,bpp,palette,kind):
  addr%=65536
  k=(addr,bpp,palette,kind)
  if k not in local:
   raw=vr[addr:addr+bpp*8]
   offsets=source(raw)
   pix=decode(rom[offsets[0]:offsets[0]+bpp*8],bpp)[0] if offsets else d[bpp][addr//(8*bpp)]
   a=rgba[palette+pix];a[pix==0]=0
   key=ident(a)
   if a.any():
    blocks.setdefault(key,a)
    records.append([tag,kind,key,f'{addr:04X}',bpp,palette,','.join(f'{p:06X}' for p in offsets),hashlib.sha256(raw).hexdigest()[:16]])
   local[k]=a
  return local[k]
 for layer,sc in enumerate(regs['bgsc'][:3]):
  bpp=2 if layer==2 else 4
  kind=f'BG{layer+1}';base=((regs['bg_tile_adr']>>(layer*4))&15)*8192
  cols=64 if sc&1 else 32;rows=64 if sc&2 else 32
  img=np.zeros((rows*8,cols*8,4),'u1')
  entries=np.frombuffer(vr,'<u2',count=cols*rows,offset=(sc&252)*512).reshape(rows//32,cols//32,32,32).transpose(0,2,1,3).reshape(rows,cols)
  cells=[]
  for y,x in np.ndindex(entries.shape):
   val=int(entries[y,x]);addr=base+(val&1023)*bpp*8
   a=tile(addr,bpp,((val>>10)&7)*(1<<bpp),kind)
   cells.append([ident(a) if a.any() else None,val])
   img[y*8:y*8+8,x*8:x*8+8]=a[::(-1 if val&32768 else 1),::(-1 if val&16384 else 1)]
  meta['mapas'][kind]={'colunas':cols,'linhas':rows,'celulas':cells}
  save(img,'mapas/'+tag+'_'+kind)
  if layer==0 and n==3:
   for a in local.values():
    if (a[:,:,3]==255).all() and len(np.unique(a.reshape(-1,4),axis=0))>=4:bgcounts[ident(a)]+=1
 (out/'dados'/(tag+'.json')).write_text(json.dumps(meta,separators=(',',':')))
 canvas=np.zeros((224,256,4),'u1');parts={}
 for i in reversed(range(128)):
  x,y,t,at=oam[i*4:i*4+4];hi=(oam[512+i//4]>>(i%4*2))&3
  x-=256*(hi&1);size=16 if hi&2 else 8
  if y>256-size:y-=256
  if x+size<=0 or y>=224:continue
  obj=np.empty((size,size,4),'u1')
  for dy in range(size//8):
   for dx in range(size//8):
    idx=((t+dy*16)&240)|((t+dx)&15)
    a=tile(0xc000+8192*(at&1)+idx*32,4,128+((at>>1)&7)*16,'OBJ')
    obj[dy*8:dy*8+8,dx*8:dx*8+8]=a
  if not obj.any():continue
  key=ident(obj);objects.setdefault(key,obj)
  obj=obj[::(-1 if at&128 else 1),::(-1 if at&64 else 1)]
  parts[i]=(x,y,obj)
  uses.append([tag,i,x,y,size,key,t,at])
  yy,xx=np.nonzero(obj[:,:,3]);ok=(xx+x>=0)&(xx+x<256)&(yy+y>=0)&(yy+y<224)
  canvas[yy[ok]+y,xx[ok]+x]=obj[yy[ok],xx[ok]]
 save(canvas,'cenas/'+tag+'_OBJ')
 if all(i in parts for i in range(4)):
  x,y,_=parts[0];ship=np.zeros((32,32,4),'u1')
  if all((parts[i][0]-x,parts[i][1]-y) in [(0,0),(15,0),(16,0),(0,16),(15,16),(16,16)] and len(parts[i][2])==16 for i in range(4)):
   for i in reversed(range(4)):
    u,v,a=parts[i];yy,xx=np.nonzero(a[:,:,3]);ship[yy+v-y,xx+u-x]=a[yy,xx]
   ships.setdefault(ident(ship),(ship,[]))[1].append((n,x,y))
 stats.append([tag,n*1000,stage,*regs['hscroll'][:3],*regs['vscroll'][:3],len(parts)])
print(len(objects),len(blocks),len(ships),len(records),sum(bool(r[6]) for r in records))
for key,(ship,loc) in ships.items():save(ship,'naves/'+key)
for group,items,size,cols in [('objetos',objects,16,32),('blocos',blocks,8,64)]:
 atlas=np.zeros((((len(items)+cols-1)//cols)*size,cols*size,4),'u1')
 for i,(key,a) in enumerate(items.items()):
  y,x=divmod(i,cols);atlas[y*size:y*size+len(a),x*size:x*size+len(a)]=a
  save(a,group+'/'+key)
 save(atlas,group)
 table(group,'id coluna linha tamanho',[[k,i%cols,i//cols,len(a)] for i,(k,a) in enumerate(items.items())])
table('enderecos','cena camada id VRAM_hex bits paleta ROM_hex_alinhado hash_indices',records)
table('posicoes','cena slot x y tamanho id tile atributos',uses)
table('capturas','cena quadro fase scrollX1 scrollX2 scrollX3 scrollY1 scrollY2 scrollY3 objetos',stats)
table('naves','id captura x y',[[k,n,x,y] for k,(_,loc) in ships.items() for n,x,y in loc])
print([(k,len(l),l[0]) for k,(_,l) in ships.items()][:12])
print(list(bgcounts)[:6])
