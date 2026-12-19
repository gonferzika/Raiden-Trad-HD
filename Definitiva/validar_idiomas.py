from captura import *
from PIL import Image
import hashlib,re,zipfile
def same(a,b):
 return a.read_bytes()==b.read_bytes()
def verify():
 rows=[r.split('|') for r in (D/'idiomas.txt').read_text(encoding='utf-8-sig').splitlines()]
 assert len(rows)==len({r[0] for r in rows})==136
 assert all(len(r)==11 and all(v.strip() for v in r) for r in rows)
 root=D/'linguaC'
 assert same(root/'RaidenTradSNESRecomp.exe',D/'Raiden Trad HD/Jogo/RaidenTradSNESRecomp.exe')
 assert same(root/'pack/idiomas.bin',D/'Raiden Trad HD/Jogo/pack/idiomas.bin')
 for i in range(10):
  folder=root/str(i)
  assert list(map(int,(folder/'preferencias.txt').read_text().split()))==[0,1,1,1-i%2,(i+1)%10]
  for file in ['visual.png','ajustes.png','frame_001500.png','frame_001900.png']:
   with Image.open(folder/file) as frame:frame.verify()
 print('10 idiomas OK')
 with zipfile.ZipFile(D/'Raiden-Trad-HD-Windows.zip') as z:
  for path in z.namelist():
   assert z.read(path)==(D/path).read_bytes(),path
 pad=D/'localpad'
 log=(pad/'log.txt').read_text(errors='replace')
 events={int(f):(w,int(raw),int(dz)) for f,w,raw,dz in re.findall(r'\[PADTEST\] frame=(\d+) word=(\w+) raw=(\d) dead=(\d+)',log)}
 assert events[8]==('092140',1,30) and events[13][0]=='000000'
 assert events[18]==('201000',1,55) and events[23][0]=='000000'
 assert events[33]==('001000',1,55) and events[43][0]=='000001'
 assert 'cheats=7,0 lives=3,3 bombs=3,3' in log
 assert [int(i) for i in re.findall(r'\[AUTO\] \d+ (\d) 3 3',log)]==[1,0,0,0,1,1]
 assert next(pad.glob('pad-*-1.txt')).read_text().split()[5]=='11'
 print('SDL / remapeamento / cheats OK')
 for mode,ref,options in [('Opcoes Classico','Entrega original','11211'),('Opcoes PT','Entrega Windows','00300')]:
  game=D/mode/'Raiden Trad HD/Jogo'
  old=D/ref/'Raiden Trad HD/Jogo/Prova'
  assert same(game/'RaidenTradSNESRecomp.exe',pad/'RaidenTradSNESRecomp.exe')
  assert same(game/'raiden.sfc',R/'rom/raiden.sfc')
  assert ''.join((game/'preferencias.txt').read_text().split())==options
  assert '"event":"exit","frame":2601' in (game/'prova.log').read_text(errors='replace')
  assert same(game/'Prova/audio.wav',old/'audio.wav')
  n=0
  for f in range(100,2601,50):
   file=f'frame_{f:06}.png'
   img=game/'Prova'/file
   if options[-1]=='1':
    orig=D/'original87'/file
    assert orig.exists()
    with Image.open(orig) as a,Image.open(img) as b:
     assert a.convert('RGB').resize((512,448),Image.Resampling.NEAREST).tobytes()==b.convert('RGB').tobytes(),file
   else:
    with Image.open(img) as frame:frame.verify()
   n+=1
  print(mode,n,'imagens e audio OK')
  assert n==51
if __name__=='__main__':verify()
