from mapas import *
from collections import Counter
out=root/'mundo'
out.mkdir(exist_ok=True)
for layer in range(2):
 rows={}; top=0
 for n in range(1800,10151,50):
  r=json.loads(read(n,'regs.json'))
  top+=(r['vscroll'][layer]-top+128)%256-128
  m,px=list(layers(n))[layer]
  if n%500==0:print(layer,n,top)
  for ty in range((top+16)//8,(top+208)//8):
   rows.setdefault(ty,(m[ty%32,:44].copy(),px[(ty%32)*8:(ty%32+1)*8,:352].copy()))
 with (out/f'bg{layer}.bin').open('wb') as f:
  for y,(m,px) in sorted(rows.items()):f.write(struct.pack('<i',y)+m.tobytes())
 for y in range(256,min(rows)*8,-512):
  pic=np.vstack([rows[t][1] if t in rows else np.zeros((8,352,4),'u1') for t in range(y//8-64,y//8)])
  Image.fromarray(pic).save(out/f'bg{layer}_{256-y}.png')
