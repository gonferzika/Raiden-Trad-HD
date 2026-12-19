from oam import *
from collections import Counter
def coletar():
 parts={}
 antigos=Counter()
 for f in range(93650,108000,50):
  for i,x,y,t,a,l,r in objetos(f):
   key=t,r['planos']
   if key in known:
    antigos[known[key]]+=1
   elif l>=4 or (l==3 and t!=32):
    if key not in parts:
     parts[key]=dict(r,primeiro=f,ultimo=f,indice=len(parts),modos=set())
    item=parts[key]
    item['ultimo']=f
    item['modos'].add((l,a))
 return list(parts.values()),antigos
if __name__=='__main__':
 parts,antigos=coletar()
 print('shared',sorted(antigos))
 sheet=Image.new('RGBA',(16*18,18*((len(parts)+15)//16)),(60,60,80,255))
 for j,r in enumerate(parts):
  print(j,r['tile'],r['primeiro'],r['ultimo'],sorted(r['modos']))
  sheet.alpha_composite(sprite(dict(r,atributo=0)),(18*(j%16),18*(j//16)))
 sheet.save(here/'pecas.png')
