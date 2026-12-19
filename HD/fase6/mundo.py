from camera import *
deck=np.zeros((2048,352,4),dtype='u1')
for n in range(59900,63551,100):
 s,run,y,z,r=camera(n)
 (m,a),(k,b),_=layers(n)
 rows=(y+np.arange(16,216))%256
 deck[25600+y+16:25600+y+216]=b[rows,:352]
 print(n,y,np.unique(m[rows//8,:44])[:3],np.count_nonzero(b[rows,:352,:3]))
deck[~deck[:,:,:3].any(axis=2)]=0
deck[:600]=0
deck[1280:]=0
art=Image.fromarray(deck)
print(art.getbbox())
art.crop(art.getbbox()).save(root/'convés.png')


