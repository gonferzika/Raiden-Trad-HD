"""Build a palette-independent tile index for the Raiden HD presenter."""
from pathlib import Path
import csv,struct,hashlib
root=Path(__file__).resolve().parent
g=root/'Graficos'
run=root/'build/campanha-20261216-210224'
pack=root/'HD/pack'
def rows(name):
 with (g/(name+'.csv')).open(encoding='utf-8-sig') as f:
  yield from csv.DictReader(f,delimiter=';')
cache={}
def get(n,kind):
 if (n,kind) not in cache:cache[n,kind]=(run/f'etapa{n}.{kind}.bin').read_bytes()
 return cache[n,kind]
def number(s):return int(s.split('_')[1])//1000
# Per record: ASCII key, kind (BG 2/4, OBJ 8/16, ship 32), origin,
# orientation, nominal palette, packed planar bytes (up to four tiles).
records={}
def add(key,kind,n,pal,raw,x=0,y=0,flip=0):
 palette=get(n,'cgram')[pal*2:pal*2+(8 if kind==2 else 32)]
 assert len(raw) in [16,32,128]
 records.setdefault((key,kind,x,y,raw),struct.pack('<16s4B32s128s',key.encode(),kind,x,y,flip,palette,raw))
for r in rows('enderecos'):
 if r['camada']=='OBJ':continue
 n=number(r['cena']);a=int(r['VRAM_hex'],16);bits=int(r['bits'])
 raw=get(n,'vram')[a:a+bits*8]
 assert hashlib.sha256(raw).hexdigest()[:16]==r['hash_indices']
 add(r['id'],bits,n,int(r['paleta']),raw)
def obj(n,slot,size):
 o=get(n,'oam'); v=get(n,'vram')
 x,y,t,at=o[4*slot:4*slot+4]
 base=0xc000+(at&1)*8192
 raw=bytearray()
 for dy in range(size//8):
  for dx in range(size//8):
   pos=base+32*(((t+16*dy)&240)|((t+dx)&15))
   raw.extend(v[pos:pos+32])
 return 128+((at>>1)&7)*16,bytes(raw),at>>6,x,y
for r in rows('posicoes'):
 n=number(r['cena']);size=int(r['tamanho'])
 pal,raw,*_=obj(n,int(r['slot']),size)
 add(r['id'],size,n,pal,raw)
for r in rows('naves'):
 n=int(r['captura'])
 for i in range(4):
  pal,raw,flip,x,y=obj(n,i,16)
  add(r['id'],32,n,pal,raw,(x-int(r['x']))%256,(y-int(r['y']))%256,flip)
extra=pack.parent/'efeitos/extra.bin'
if extra.exists():
 data=extra.read_bytes()
 fmt=struct.Struct('<16s4B32s128s')
 for offset in range(0,len(data),fmt.size):
  key,kind,x,y,flip,palette,raw=fmt.unpack_from(data,offset)
  key=key.rstrip(b'\0').decode('ascii')
  records.setdefault((key,kind,x,y,raw),data[offset:offset+fmt.size])
with (pack/'tiles.bin').open('wb') as f:
 f.write(b'RDHD0001')
 for record in records.values():f.write(record)
print(len(records),'records')
for line in (pack/'lista.txt').read_text().splitlines():
 key=line.split()[1]; print(key,[(k[2:4],hashlib.md5(k[-1]).hexdigest()[:6]) for k in records if k[0]==key])
