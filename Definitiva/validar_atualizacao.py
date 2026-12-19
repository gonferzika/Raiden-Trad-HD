from pathlib import Path
import zipfile, hashlib, re, itertools
from PIL import Image
D=Path(__file__).resolve().parent
live=D/'Raiden Trad HD'
exe=live/'Jogo/RaidenTradSNESRecomp.exe'
with zipfile.ZipFile(D/'Raiden-Trad-HD-Windows.zip') as z:
    manifest=z.read(live.name+'/SHA256.txt').decode().splitlines()
    for row in manifest:
        digest,name=row.split('  ',1)
        data=z.read(live.name+'/'+name)
        assert hashlib.sha256(data).hexdigest()==digest,name
        if name not in ('Jogo/config.ini','Jogo/keybinds.ini'):
            assert data==(live/name).read_bytes(),name
    assert len(z.namelist())==len(manifest)+1
print(len(manifest),'files OK')
rows=[row.split('|') for row in (D/'idiomas.txt').read_text(encoding='utf-8-sig').splitlines()]
assert all(len(r)==11 and all(t.strip() for t in r) for r in rows)
assert len(rows)==len(set(r[0] for r in rows))==136
def log(name):
    return (D/name).read_text(errors='ignore')
def same(name):
    assert (D/name/exe.name).read_bytes()==exe.read_bytes()
same('OndaHD')
w=[list(map(int,line.split())) for line in re.findall(r'WAVE ([0-9 ]+)',log('OndaHD/teste.log'))]
bursts=[list(group) for active,group in itertools.groupby(w,key=lambda row:row[1]>128) if active]
assert len(bursts)==3
for burst in bursts:
    assert [(row[0]-burst[0][0],row[2]) for row in burst]==[(i,i) for i in range(112)]
with Image.open(D/'OndaHD/frame_000805.png') as shot:
    colors=shot.convert('RGB').getcolors(512*448)
    assert sum(n for n,c in colors if c==(7,20,35))<50
print('3 x 112 frames, stats OK')
same('MenusHD')
stages=re.findall(r'\[STAGE\] (\d) RAM=(\d) lives=3 bombs=3',log('MenusHD/fases/log.txt'))
assert stages==[(str(i),str(i-1)) for i in range(1,9)],stages
for key in ['confirmar','seletor']:
    with Image.open(D/'MenusHD'/(key+'.png')) as img:
        assert img.size==(1024,896)
print('8 stages OK')
same('ControleHD')
s=log('ControleHD/log.txt')
assert 'cheats=7,0 lives=3,3 bombs=3,3' in s
assert 'frame=18 word=201000 raw=1 dead=55' in s
assert [int(i) for i in re.findall(r'\[AUTO\] \d+ (\d) 3 3',s)]==[1,0,0,0,1,1]
print('SDL OK')
