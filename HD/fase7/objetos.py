from oam import *
def grupo(f,tiles,x0,y0,w,h):
 im=Image.new('RGBA',(w,h))
 for i,x,y,t,a,l,r in objetos(f):
  if t in tiles and l>=4:im.alpha_composite(sprite(r),(x-x0,y-y0))
 return im
def folha(nome,figuras):
 im=Image.new('RGBA',(128,128))
 for i,fig in enumerate(figuras):
  print(nome,i,fig.getbbox())
  im.alpha_composite(fig,(i%2*64+(64-fig.width)//2,i//2*64+(64-fig.height)//2))
 im.save(here/(nome+'.png'))

def buscar(inicio,fim,cor):
 dados={}
 for f in range(inicio,fim,50):
  for i,x,y,t,a,l,r in objetos(f):
   if l==cor and (t,r['planos']) not in known:
    dados.setdefault(t,r)
 return dados
def montar(d,lista):
 im=Image.new('RGBA',(32,32))
 for i,t in enumerate(lista):
  im.alpha_composite(sprite(dict(d[t],atributo=0)),(i%2*16,i//2*16))
 return im
def trilhos():
 d=buscar(79400,84600,4)
 print(sorted(d))
 for base,nome in [(288,'trilhoH'),(160,'trilhoV')]:
  grupos=[[t,t+2,t+32,270 if t==172 else t+34] for t in range(base,base+16,4)]
  folha(nome,[montar(d,g) for g in grupos])
  for g in grupos:
   for t in g:yield d[t]
if __name__=='__main__':
 pecas=list(trilhos())
 import oam
 oam.read=lambda f,s:(here/'original-alt'/f'f{f}.{s}').read_bytes()
 nave=grupo(79000,range(416,430),45,10,48,64)
 pecas.extend(buscar(79000,79050,5)[t] for t in range(416,430,2))
 oam.read=read
 d=buscar(86000,87000,6)
 print(sorted(d))
 pecas.extend(d[t] for t in [192,194,196,198,200,202,204,206,166,422,424,426,428])
 folha('chefe',[nave,grupo(87000,range(192,197),22,161,32,48),grupo(87000,range(198,208),110,17,48,32),sprite(d[166])])
 folha('tampas',[sprite(d[t]) for t in [422,424,426,428]])
 with (here.parent/'pack/unidades7.bin').open('wb') as out:
  for i,r in enumerate(pecas):out.write(struct.pack('<HH128s',r['tile'],700+i,r['planos']))
