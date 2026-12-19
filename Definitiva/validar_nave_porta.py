from pathlib import Path
from PIL import Image,ImageChops
import zipfile,hashlib
d=Path(__file__).resolve().parent
before,after=d/'NaveAntes',d/'NaveDepois'
shots=list(before.glob('frame*.png'))
assert len(shots)==36
for p in shots:
 a=Image.open(p).convert('RGB')
 b=Image.open(after/p.name).convert('RGB')
 x,y,r,t=ImageChops.difference(a,b).getbbox()
 assert 0<r-x<=128 and 0<t-y<=128
for key in ('0e5d29dbab5efd0e','518db1ae6a779f9e','a83dfbd92170c016'):
 path='pack/'+key+'.png'
 old=Image.open(before/path).convert('RGBA')
 new=Image.open(after/path).convert('RGBA')
 assert sum(new.getchannel('A').histogram()[1:-1])>0
 assert all(new.getpixel((x,y))[3]<=old.getpixel((x,y))[3] for x in range(128) for y in range(128))
 print(key,old.getcolors(16384) and sum(n for n,c in old.getcolors(16384) if c==(8,12,33,255)),sum(n for n,c in new.getcolors(16384) if c==(8,12,33,255)))
 assert (d/'Raiden Trad HD/Jogo'/path).read_bytes()==(after/path).read_bytes()
boss=d/'PortaAereo'
def hp(p):return int.from_bytes(p.read_bytes()[0x1057:0x1059],'little')
assert hp(d.parent/'HD/fase2/original/f18250.wram.bin')==800
for n in range(12):
 for i in range(4):
  name=f'b{n}_{i}.wram.bin'
  assert (boss/'classic2'/name).read_bytes()==(boss/'hd2'/name).read_bytes()
assert [hp(boss/'hd2'/f'b{n}_0.wram.bin') for n in range(11)]==[258,233,205,177,149,121,93,65,37,9,0]
live=d/'Raiden Trad HD'
assert (live/'Jogo/RaidenTradSNESRecomp.exe').read_bytes()==(after/'RaidenTradSNESRecomp.exe').read_bytes()==(boss/'RaidenTradSNESRecomp.exe').read_bytes()
with zipfile.ZipFile(d/'Raiden-Trad-HD-Windows.zip') as z:
 for row in z.read(live.name+'/SHA256.txt').decode().splitlines():
  digest,name=row.split('  ',1)
  data=z.read(live.name+'/'+name)
  assert hashlib.sha256(data).hexdigest()==digest
  if name not in ('Jogo/config.ini','Jogo/keybinds.ini'):assert data==(live/name).read_bytes()
print('36 frames, 3 poses, 48 RAM snapshots, ZIP OK')
