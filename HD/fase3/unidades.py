from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
import struct
from collections import Counter
known={(t,r) for path in ['../pack/unidades.bin','../pack/unidades2.bin'] for t,i,r in struct.iter_unpack('<HH128s',open(path,'rb').read())}
def entries(path):
 for f,s,a,p,z,h,g,b,r in struct.iter_unpack('<I6H32s128s',open(path,'rb').read()):
  t=a&511
  if g==2 and not h and (t,r) not in known:yield f,s,t,p%256,p//256,a>>14,a>>9&7,b,r

parts={}
for source in ['variantes.bin','antes.bin']:
 if not Path(source).exists():continue
 for f,s,t,x,y,k,p,b,r in entries(source):
  if t<8:kind=300 if f<33089 else 301 if f<33105 else 302
  elif t==136:kind=303
  elif 160<=t<=170:kind=304
  elif 174<=t<=204 or 296<=t<=320:kind=305
  elif 224<=t<=238:kind=306 if f<27000 else 307
  elif t in (266,268,290,292):kind=315
  elif t in (392,394,420,422):kind=308
  elif t>=416:kind=309
  elif f<27000:kind=310
  elif f<29000:kind=311
  elif f<31000:kind=312
  elif t in (334,352,356,358):kind=313
  else:kind=314
  parts.setdefault((t,r),kind)
with open('../pack/unidades3.bin','wb') as out:
 for (t,r),kind in sorted(parts.items()):out.write(struct.pack('<HH128s',t,kind,r))
print(len(parts),Counter(parts.values()))
