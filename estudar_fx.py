from pathlib import Path
import numpy as np,csv
from PIL import Image
from collections import Counter
d=Path('build/campanha-20261216-210224')
def decode(n):
 v=np.fromfile(d/f'etapa{n}.vram.bin','u1')[0xc000:]
 bits=np.unpackbits(v).reshape(-1,2,8,2,8).transpose(0,2,4,1,3).reshape(-1,8,8,4)
 tiles=(bits @ (1<<np.arange(4))).astype('u1')
 pal=np.fromfile(d/f'etapa{n}.cgram.bin','<u2')[128:]
 rgb=(pal[:,None]>>np.array([0,5,10]))&31
 pal=((rgb<<3)|(rgb>>2)).astype('u1').reshape(8,16,3)
 pal[:,0]=[12,15,28]
 return tiles,pal
rows=list(csv.DictReader(open('Graficos/posicoes.csv',encoding='utf-8-sig'),delimiter=';'))
if __name__=='__main__':
 t,p=decode(3)
 for i in range(8):
  a=Counter((int(r['tile'])+256*(int(r['atributos'])&1),int(r['tamanho'])) for r in rows if int(r['atributos'])>>1&7==i)
  print(i,a.most_common(16))
 for k in range(2):
  a=t[k*256:(k+1)*256].reshape(16,16,8,8).transpose(0,2,1,3).reshape(128,128)
  Image.fromarray(p[2][a].repeat(4,0).repeat(4,1)).save(f'HD/efeitos/vram{k}.png')
