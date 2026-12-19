from mapas import *
from collections import Counter,defaultdict
from hashlib import md5
out=root/'sprites'
out.mkdir(exist_ok=True)
def render(raw,col,size):
 c=(np.frombuffer(col,'<u2')[:,None]>>np.array([0,5,10]))&31
 rgba=np.column_stack(((c<<3)|(c>>2),np.full(16,255))).astype('u1')
 indices=decode(raw[:size*size//2],4).reshape(size//8,size//8,8,8).transpose(0,2,1,3).reshape(size,size)
 pixels=rgba[indices];pixels[indices==0]=0
 return pixels
def assemble(n,start,end,name):
 v,o=read(n,'vram.bin'),read(n,'oam.bin')
 col=read(n,'cgram.bin')
 pieces=[]
 for i in range(start,end+1):
  x,y,t,a=o[4*i:4*i+4];hi=(o[512+i//4]>>(i%4*2))&3
  size=16 if hi&2 else 8
  x-=256*(hi&1)
  if y>256-size:y-=256
  base=0xc000+8192*(a&1);offset=256+((a>>1)&7)*32
  raw=bytearray()
  for dy in range(size//8):
   for dx in range(size//8):
    j=base+32*(((t+dy*16)&240)|((t+dx)&15))
    raw+=v[j:j+32]
  b=render(raw,col[offset:offset+32],size)
  pieces.append((x,y,b[::(-1 if a&128 else 1),::(-1 if a&64 else 1)],t+256*(a&1)))
 x0=min(x for x,y,b,t in pieces);y0=min(y for x,y,b,t in pieces)
 data=np.zeros((max(y+len(b) for x,y,b,t in pieces)-y0,max(x+len(b) for x,y,b,t in pieces)-x0,4),'u1')
 for x,y,b,t in reversed(pieces):
  yy,xx=np.nonzero(b[:,:,3]);data[y-y0+yy,x-x0+xx]=b[yy,xx]
 Image.fromarray(data).save(out/(name+'.png'))
if __name__=='__main__':
 assemble(7600,60,102,'chefe')
 assemble(7600,64,102,'casco')
 assemble(9000,10,13,'torre')
 assemble(4600,10,13,'jato')
 assemble(4600,26,42,'pesado')
 assemble(4600,18,21,'leve')
