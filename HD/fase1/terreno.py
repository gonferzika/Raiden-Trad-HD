from mapas import *
out=root/'mundo'
base=np.zeros((3584,352,4),'u1')
used=set()
for n in range(2400,10251,50):
 ram=read(n,'wram.bin')
 r=json.loads(read(n,'regs.json'))
 off=int.from_bytes(ram[0x17:0x19],'little',signed=True)+256
 off+=(r['vscroll'][0]-off+128)%256-128
 layers0=list(layers(n))
 pal=int.from_bytes(read(n,'cgram.bin')[:2],'little')
 for h in range(16,208):
  y=3328+off+h
  if y in used or y<0 or y>=3584: continue
  used.add(y)
  dest=base[y]
  dest[:]=[(pal>>i&31)*8 for i in (0,5,10)]+[255]
  for i,(m,p) in enumerate(layers0[:2]):
   sy=(h+r['vscroll'][i])%256
   high=np.repeat((m[sy//8,:44]&8192)>0,8)
   mask=(p[sy,:352,3]>0)
   if i:mask&=(high&~prior)|~solid
   dest[mask]=p[sy,:352][mask]
   prior,solid=high,mask
for i in range(6):
 bottom=3072-512*i
 Image.fromarray(base[bottom-528:min(bottom+16,3584)] if bottom>=528 else base[:bottom+16]).save(out/f'p{i+1}.png')
print(min(used),max(used),len(used))
