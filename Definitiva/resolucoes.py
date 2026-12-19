from captura import *
from PIL import Image
import numpy as np
game=D/'Entrega Windows/Raiden Trad HD/Jogo'
for size,mode in [('1600x900','1'),('1024x896','0'),('1280x720','1'),('1920x1080','1'),('2560x1440','1'),('3840x2160','1')]:
 run('saida/'+size,True,game,end=2401,start=800,step=800,size=size,extra=dict(RAIDEN_DEFINITIVE='1',RAIDEN_WIDE=mode))
 for n in [800,1600,2400]:
  im=Image.open(D/f'saida/{size}/frame_{n:06d}.png')
  assert im.size==tuple(map(int,size.split('x')))
  if n!=1600:assert im.convert('RGB').getbbox()
 print(size,'OK',flush=True)
for n in [800,1600,2400]:
 a=np.array(Image.open(D/f'saida/1600x900/frame_{n:06d}.png'))[2:898,288:1312,:3]
 b=np.array(Image.open(D/f'saida/1024x896/frame_{n:06d}.png'))[:,:,:3]
 print(n,np.mean(a!=b),flush=True)
 assert np.array_equal(a,b)
