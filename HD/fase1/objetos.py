from mapas import *
from collections import Counter
import csv,hashlib
from collections import defaultdict
objects=defaultdict(list)
alltiles=defaultdict(set)
def inventory():
 out=root/'objetos';out.mkdir(exist_ok=True)
 for n in range(1800,10601,50):
  v,o=read(n,'vram.bin'),read(n,'oam.bin')
  col=read(n,'cgram.bin')
  pal=np.frombuffer(col,'<u2')
  c=(pal[:,None]>>np.array([0,5,10]))&31
  rgba=np.column_stack(((c<<3)|(c>>2),np.full(256,255))).astype('u1')
  for i in range(128):
   x,y,t,a=o[4*i:4*i+4]; hi=(o[512+i//4]>>(i%4*2))&3
   size=16 if hi&2 else 8
   u=x-256*(hi&1)
   if y>256-size:y-=256
   if u+size<=0 or y>=224:continue
   start=0xc000+8192*(a&1)
   offset=128+((a>>1)&7)*16
   raw=bytearray()
   for dy in range(size//8):
    for dx in range(size//8):
     j=start+32*(((t+dy*16)&240)|((t+dx)&15))
     raw+=v[j:j+32]
   if not any(raw):continue
   indices=decode(raw,4).reshape(size//8,size//8,8,8).transpose(0,2,1,3).reshape(size,size)
   pixels=rgba[offset+indices];pixels[indices==0]=0
   key=hashlib.sha256(pixels.tobytes()).hexdigest()[:16]
   if key not in objects:Image.fromarray(pixels).save(out/(key+'.png'))
   objects[key].append((n,i,u,y,t+(a&1)*256,a>>6,(a>>1)&7,size))
   alltiles[key].add(struct.pack('<16s4B32s128s',key.encode(),size,0,0,0,col[offset*2:offset*2+32],raw))
 with (root/'objetos.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow('key frame slot x y tile flip pal size'.split())
  for k,positions in objects.items():w.writerows((k,*p) for p in positions)
 (root/'objetos.bin').write_bytes(b''.join(b''.join(sorted(s)) for s in alltiles.values()))
 print('Unique',len(objects),'patterns',len({r[-128:] for s in alltiles.values() for r in s}))
if __name__=='__main__':inventory()
