"""Reconstitui a geometria da estação usando os mapas BG1 e BG2 da ROM."""
from camera import *
top=-35200
station=np.zeros((4352,352,4),dtype='u1')
for n in range(78700,86800,200):
 s,run,y,z,r=camera(n)
 (m,a),(k,b),_=layers(n)
 a[np.repeat(np.repeat(m>>10==5,8,axis=0),8,axis=1)]=0
 b[np.repeat(np.repeat(k>>10!=9,8,axis=0),8,axis=1)]=0
 h=np.arange(42,159)
 row=a[(y+h)%256,:352]
 hull=b[(z+h)%256,:352]
 mask=hull[:,:,3]>0
 row[mask]=hull[mask]
 station[y+h-top]=row
present=station[:,:,3].any(axis=1)
print(np.where(np.diff(present.astype(int)))[0]+1+top)
im=Image.fromarray(station)
print(im.getbbox())
im.save(root/'estacao.png')
for i in range(8):
 print(i,top+512*i,im.crop((0,512*i,352,512*i+512)).getbbox())



im.save(root.parent/'pack/estrutura7.png')
