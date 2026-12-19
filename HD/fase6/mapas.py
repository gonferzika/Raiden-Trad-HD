"""Decode original layer data from the supplied game for texture registration."""
import numpy as np,json,struct
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parent
def read(n,s):return (root/'original'/f'f{n}.{s}').read_bytes()
def decode(raw,bpp):
 bits=np.unpackbits(np.frombuffer(raw,dtype='u1')).reshape(-1,bpp//2,8,2,8).transpose(0,2,4,1,3).reshape(-1,8,8,bpp)
 return (bits @ (1<<np.arange(bpp))).astype('u1')
def layers(n):
 r=json.loads(read(n,'regs.json'))
 v=read(n,'vram.bin')
 p=np.frombuffer(read(n,'cgram.bin'),'<u2')
 c=(p[:,None]>>np.array([0,5,10]))&31
 pal=np.column_stack(((c<<3)|(c>>2),np.full(256,255))).astype('u1')
 for i,sc in enumerate(r['bgsc'][:3]):
  b=2 if i==2 else 4
  cols=64 if sc&1 else 32
  base=((r['bg_tile_adr']>>(i*4))&15)*8192
  m=np.frombuffer(v,'<u2',count=cols*32,offset=(sc&252)*512).reshape(-1,32,32).transpose(1,0,2).reshape(32,cols)
  indices=decode(v,b)[((m&1023)+base//(8*b))%(65536//(8*b))]
  indices=np.where((m&32768)[:,:,None,None],indices[:,:,::-1],indices)
  indices=np.where((m&16384)[:,:,None,None],indices[:,:,:,::-1],indices)
  pixels=pal[indices+(((m>>10)&7)<<b)[:,:,None,None]]
  pixels[indices==0]=0
  yield m,pixels.transpose(0,2,1,3,4).reshape(256,cols*8,4)
if __name__=='__main__':
 import sys
 for n in map(int,sys.argv[1:]):
  for i,(m,px) in enumerate(layers(n)):
   Image.fromarray(px).save(root/f'map{n}_{i}.png')
   print(n,i, np.count_nonzero(px[:,:,3]),len(np.unique(m)))
