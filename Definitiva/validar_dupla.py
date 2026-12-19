from captura import *
from PIL import Image
import hashlib
for mode in ['classico','remaster']:
 path=D/('Teste Classico HD' if mode=='classico' else 'Teste Remaster')/'Raiden Trad HD/Jogo'
 folder='par-'+mode
 classic=mode=='classico'
 run(folder,True,path,D/'dupla.txt',2601,'1600x900' if classic else '512x448',100,1500,dict(RAIDEN_DEFINITIVE='1',RAIDEN_CLASSIC=str(int(classic)),RAIDEN_WIDE=str(int(classic))))
 if classic:
  run('par-rom',False,D/'original87',D/'dupla.txt',2601,'256x224',100,1500)
  for n in range(1500,2601,100):
   file=f'frame_{n:06}.png'
   with Image.open(D/folder/file) as dest, Image.open(D/'par-rom'/file) as src:
    assert src.convert('RGB').resize((1024,896),Image.Resampling.NEAREST).tobytes()==dest.convert('RGB').crop((288,2,1312,898)).tobytes(),n
 assert (D/folder/'audio.wav').read_bytes()==(D/'par-rom/audio.wav').read_bytes()
 print(mode,'OK',flush=True)
