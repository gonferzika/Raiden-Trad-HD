from oam import *
pieces={}
for f in range(63600,72000,50):
 for i,x,y,t,a,l,r in objetos(f):
  if l==4 and 160<=t<=198 or l==6 and 392<=t<=398:
   pieces.setdefault(t,r)
assert len(pieces)==16
sheet=Image.new('RGBA',(96,96))
with (here.parent/'pack/unidades6.bin').open('wb') as out:
 for j,(t,r) in enumerate(sorted(pieces.items())):
  out.write(struct.pack('<HH128s',t,600+j,r['planos']))
  sheet.alpha_composite(sprite(dict(r,atributo=0)),(8+48*(j//4%2)+16*(j%2),8+48*(j//8)+16*(j//2%2)))
sheet.save(here/'orbital.png')
