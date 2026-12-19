from mapas import *
a=np.zeros((512,224,4),'u1')
for n in range(1800,2351,50):
 r=json.loads(read(n,'regs.json'))
 off=r['vscroll'][1]
 if n>2250:off-=512
 if 0<off<=256:off-=256
 m,px=list(layers(n))[1]
 for y in range(224):
  dest=256+off+y
  if 0<=dest<len(a):a[dest]=px[(off+y)%256,80:304]
Image.fromarray(a).save(root/'decolagem.png')

