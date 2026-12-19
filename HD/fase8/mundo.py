"""Recompose the original scenery from both SNES maps at the live scroll."""
from camera import *
top=-41100
canvas=np.zeros((6000,352,4),dtype='u1')
mask=np.zeros((6000,352),dtype='u1')
score=np.full(6000,256)
for n in range(93700,107800,150):
 if not (root/'original'/f'f{n}.wram.bin').exists():break
 s,run,y,z,r=camera(n)
 if y<top or z-y!=-1537:continue
 (m,a),(k,b),_=layers(n)
 rows=np.arange(16,224)
 rows=rows[np.abs(rows-120)<score[y+rows-top]]
 at=y+rows-top
 score[at]=np.abs(rows-120)
 lower=a[(y+rows)%256,:352]
 upper=b[(z+rows)%256,:352]
 layer=m[((y+rows)%256)//8,:44].repeat(8,axis=1)
 mask[at]=layer>>10
 use=upper[:,:,3]!=0
 mask[at]=np.where(use,16+(k[((z+rows)%256)//8,:44].repeat(8,axis=1)>>10),mask[at])
 lower[use]=upper[use]
 canvas[at]=lower
print(n)
for i in range(0,5800,100):
 if score[i]<256:print(top+i,np.unique(mask[i]),canvas[i,:,3].astype(bool).sum())
Image.fromarray(canvas).save(root/'mapa.png')
for j in range(6):
 Image.fromarray(canvas[j*1000:j*1000+1000]).save(root/f'setor{j}.png')

for i in range(9):
 bottom=-35808-i*512
 Image.fromarray(canvas[bottom-544-top:bottom-top]).save(root/f'lua{i}.png')
