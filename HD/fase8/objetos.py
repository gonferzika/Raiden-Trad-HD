"""Compile stage 8 VRAM signatures, independent of live palettes."""
from pecas import *
parts,_=coletar()
bytile={r['tile']:r for r in parts}
order=[288,290,292,294,296,298,300,302,320,322,330,
       160,162,164,166,168,170,172,174,192,194,196,198,200,202,204,206,224,226,228]
assert len(parts)==len(order) and set(bytile)==set(order)
with (here.parent/'pack/unidades8.bin').open('wb') as out:
 for j,t in enumerate(order):
  out.write(struct.pack('<HH128s',t,800+j,bytile[t]['planos']))

