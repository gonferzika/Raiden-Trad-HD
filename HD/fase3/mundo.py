"""Reconstrução da fase 3 a partir de VRAM, paletas e posição da câmera."""
from camera import *
out=root/'mundo'
out.mkdir(exist_ok=True)
sea=np.zeros((5120+16,352,4),'u1')
best=np.zeros(len(sea),int)
for n in range(24650,35751,50):
 s,run,y,z,r=camera(n)
 (a,A),(b,B),_=layers(n)
 # A estrutura superior do chefe depende de BG2 e continua se movendo
 # independentemente do fundo durante a batalha.
 if n in (31900,32200):
  Image.fromarray(B[32:192,120:240]).save(out/f'chefe{n}.png')
 for h in range(8,216):
  line=13568+y+h
  if not 0<=line<len(sea) or best[line]>=min(h,224-h):continue
  best[line]=min(h,224-h)
  row=sea[line]
  row[:]=A[(y+h)%256,:352]
  if z-y==-2816 and y+h>=-11520:
   overlay=B[(z+h)%256,:352]
   use=overlay[:,3]!=0
   row[use]=overlay[use]
  row[:,3]=255
assert best.all()
for i in range(10):
 bottom=5120-512*i
 Image.fromarray(sea[max(0,bottom-528):bottom+16]).save(out/f'porto{i+1}.png')
