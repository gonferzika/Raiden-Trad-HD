from camera import *
out=root/'mundo';out.mkdir(exist_ok=True)
pano=np.zeros((5120+64,352,4),'u1')
upper=np.zeros((8192,352,4),'u1')
mask=np.zeros(len(pano),'u1')
mask2=np.zeros(len(upper),'u1')
for n in range(10500,24701,50):
 s,run,y,z,r=camera(n)
 (a,A),(b,B),_=layers(n)
 if n%500==0:print(n,y,z,np.count_nonzero(B[:,:352,3]), sorted(set((b[:,:44]>>10).ravel().tolist()))[:10])
 for h in range(8,216):
  i,j=(y+h)%256,(z+h)%256
  line=8448+y+h
  if 0<=line<len(pano) and mask[line]<min(h,224-h):
   mask[line]=min(h,224-h)
   dest=pano[line];dest[:]=A[i,:352]
   if z-y==-256 or z-y==-2816:
    ha=np.repeat((a[i//8,:44]&8192)>0,8)
    hb=np.repeat((b[j//8,:44]&8192)>0,8)
    valid=(B[j,:352,3]!=0)&((hb&~ha)|(dest[:,3]==0))
    dest[valid]=B[j,:352][valid]
   dest[:,3]=255
  line2=z+h+11264
  if 0<=line2<len(upper) and mask2[line2]<min(h,224-h):
   mask2[line2]=min(h,224-h);upper[line2]=B[j,:352]
for i in range(10):
 bottom=5120-i*512
 tile=pano[max(0,bottom-528):bottom+16]
 Image.fromarray(tile).save(out/f'cidade{i+1}.png')
for i in range(16):
 tile=upper[i*512:(i+1)*512]
 if tile[:,:,3].any():Image.fromarray(tile).save(out/f'ponte{i}.png')
for i in (3,10):Image.fromarray(upper[i*512:i*512+704]).save(out/f'via{i}.png')
print('missing',np.where(mask==0)[0][:30])

