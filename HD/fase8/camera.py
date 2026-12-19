from mapas import *
def camera(n):
 ram=read(n,'wram.bin');r=json.loads(read(n,'regs.json'))
 coords=[]
 for k,a in enumerate([0x17,0x1d]):
  v=int.from_bytes(ram[a:a+2],'little',signed=True)+256
  coords.append(v+(r['vscroll'][k]-v+128)%256-128)
 coords=[v-65536 if v>0 else v for v in coords]
 return ram[0x1c7f]+1,ram[0x1c80],*coords,r
if __name__=='__main__':
 prev=None
 for n in range(93400,110001,50):
  if not (root/'original'/f'f{n}.wram.bin').exists():break
  s,run,y,z,r=camera(n)
  if prev!=s or n%500==0:print(n,s,run,y,z,r['hscroll'][:2],r['tm'])
  prev=s



