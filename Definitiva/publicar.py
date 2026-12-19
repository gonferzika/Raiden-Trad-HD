"""Build a portable release from the local working assets, never from a live install."""
from pathlib import Path
import hashlib,struct,zipfile,re

D=Path(__file__).resolve().parent
R=D.parent
rom=(R/'rom/raiden.sfc').read_bytes()
def digest(b):return hashlib.sha256(b).hexdigest()
if digest(rom)!='5fd7666e509f9d3cf1fd6b209dc22f2f3848f74eae7b83239d1090e031fc6df2':
 raise ValueError("Raiden Trad USA required")

# Replace matching 64-byte blocks in the stage snapshots with ROM references.
offsets={rom[i:i+64]:i for i in range(len(rom)-63)}
def delta(data):
 if len(data)!=1239585:raise ValueError('Unexpected stage format')
 raw=bytearray(data)
 refs=bytearray()
 for i in range(0,len(data)-63,64):
  block=data[i:i+64]
  if block in offsets and any(block):
   refs.extend(struct.pack('<III',i,offsets[block],64))
   raw[i:i+64]=bytes(64)
 return digest(data).encode()+raw+refs

files={name:D/name for name in ('Iniciar.exe','Guia.txt','Assistir-Bot.cmd')}
for src,dest in [('snesrecomp/LICENSE','SNESRecomp.txt'),('kits/SDL3-3.4.22/LICENSE.txt','SDL3.txt'),('kits/zlib/LICENSE','zlib.txt')]:
 files['Licencas/'+dest]=R/src
for name in ['RaidenTradSNESRecomp.exe','config.ini','keybinds.ini','libzlib.dll','SDL3.dll']:
 files['Jogo/'+name]=D/name
for p in (R/'build/camp-pad.txt',R/'HD/bot.txt'):files['Jogo/'+p.name]=p
for p in sorted((D/'pack').iterdir()):
 if not re.fullmatch(r'[\w.-]+\.png|fase[1-8]\.state|(?:idiomas|tiles|unidades[2-8]?)\.bin|lista\.txt',p.name):
  raise ValueError(p)
 files['Jogo/pack/'+p.name+('.delta' if p.suffix=='.state' else '')]=p
if len(files)!=248:raise ValueError(len(files))
dest=D/'Raiden-Trad-HD-v1.0.0-Windows-x64.zip'
manifest=[]
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for name,path in sorted(files.items()):
  b=path.read_bytes()
  if path.suffix=='.state':b=delta(b)
  if rom in b or b'c:\\users\\' in b.lower() or b'c\x00:\x00\\\x00u\x00s\x00e\x00r\x00s\x00\\\x00' in b.lower():raise ValueError(name)
  z.writestr('Raiden Trad HD/'+name,b)
  manifest.append(digest(b)+'  '+name+'\n')
 z.writestr('Raiden Trad HD/SHA256.txt',''.join(manifest))
print(dest.name,digest(dest.read_bytes()))
