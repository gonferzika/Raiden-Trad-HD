from inventario import *
from mapas import read
known={(t,r):id for name in ['unidades.bin','unidades2.bin','unidades3.bin','unidades4.bin','unidades5.bin','unidades6.bin','unidades7.bin'] for t,id,r in struct.iter_unpack('<HH128s',(here.parent/'pack'/name).read_bytes())}
def objetos(f):
 o,v,p=[read(f,k+'.bin') for k in ['oam','vram','cgram']]
 for i in range(128):
  x,y,a=struct.unpack_from('<BBH',o,i*4)
  h=o[512+i//4]>>(2*(i%4))
  x-=256*(h&1)
  if x<-15 or x>255 or 224<=y<=240 or not h&2:continue
  t=a&511
  base=49152+(8192 if t>=256 else 0)
  pal=256+32*((a>>9)&7)
  raw=b''.join(v[b:b+32] for j in [0,1,16,17] for b in [(base+32*(((t+j)&15)|((t+(j&16))&240)))%65536])
  yield i,x,y if y<224 else y-256,t,a>>14,(a>>9)&7,dict(tamanho=16,atributo=a,planos=raw,paleta=p[pal:pal+32],tile=t)
if __name__=='__main__':
 parts={}
 old=set()
 for f in range(93650,108000,50):
  for i,x,y,t,flip,pal,r in objetos(f):
   key=t,r['planos']
   if key in known:
    old.add(known[key]);continue
   j=parts.setdefault(key,(len(parts),r))[0]
   if str(f) in sys.argv:print(f,i,x,y,t,flip,pal,j)
 print(len(parts),sorted(old))
 sheet=Image.new('RGBA',(16*18,18*((len(parts)+15)//16)),(60,60,80,255))
 for j,r in parts.values():sheet.alpha_composite(sprite(r),(18*(j%16),18*(j//16)))
 sheet.save(here/'oam.png')
