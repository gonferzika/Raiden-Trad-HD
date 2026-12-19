from montar import *
from dataclasses import dataclass
import csv,sys
@dataclass
class Entry:
 f:int
 slot:int
 a:int
 xy:int
 size:int
 hd:int
 stage:int
 col:bytes
 raw:bytes
 @property
 def t(self):return self.a&511
 @property
 def pal(self):return self.a>>9&7
 @property
 def flip(self):return self.a>>14
 @property
 def x(self):return self.xy&255
 @property
 def y(self):return self.xy>>8
 @property
 def key(self):return md5(self.raw).hexdigest()[:12]
def frames():
 for r in struct.iter_unpack('<I6H32s128s',(root.parent/'auditoria.bin').read_bytes()):yield Entry(*r)
if __name__=='__main__':
 first={};counts=Counter();last={};tot=Counter()
 for o in frames():
  tot[o.hd]+=1
  if o.hd:continue
  k=(o.t,o.key,o.pal)
  first.setdefault(k,o);last[k]=o.f;counts[k]+=1
 print('slots',tot,'missing',len(first))
 records=sorted(first,key=lambda k:(k[2],first[k].f//1500,k[0]))
 sheet=np.zeros(((len(records)+15)//16*20,320,4),'u1')
 with (root/'pendentes.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow('index tile key pal first last count'.split())
  for i,k in enumerate(records):
   o=first[k];w.writerow([i,*k,o.f,last[k],counts[k]])
   xx=i%16*20;yy=i//16*20
   sheet[yy:yy+o.size,xx:xx+o.size]=render(o.raw,o.col,o.size)
 Image.fromarray(sheet).save(out/'pecas.png')
 for i in range(0,len(records),16):print(i,' '.join('%d.%d'%(k[0],k[2]) for k in records[i:i+16]))
