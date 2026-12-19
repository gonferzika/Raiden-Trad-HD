from pathlib import Path
import shutil,struct
from PIL import Image
import numpy as np
d=Path('HD/efeitos')
pack=Path('HD/pack')
idx=(d/'base.bin').read_bytes()
for i in range(0,len((d/'extra.bin').read_bytes()),180):
 rec=(d/'extra.bin').read_bytes()[i:i+180]
 if rec[:16] not in idx:idx+=rec
entries=(d/'base.txt').read_text().splitlines()
for row in (d/'efeitos.txt').read_text().splitlines():
 g,key,*_=row.split()
 assert key.encode() in idx
 src=d/'pack'/(key+'.png')
 orig=Path('Graficos')/g/src.name
 with Image.open(orig) as a,Image.open(src) as b:
  assert np.array_equal(np.asarray(a)[:,:,3].repeat(4,0).repeat(4,1),np.asarray(b)[:,:,3]),key
 shutil.copyfile(src,pack/src.name)
 entries.append(g+' '+key)
(pack/'tiles.bin').write_bytes(idx)
(pack/'lista.txt').write_text('\n'.join(entries)+'\n',encoding='ascii')
print(len(entries),'ativos')
