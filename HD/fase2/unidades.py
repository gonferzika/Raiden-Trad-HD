"""Registrar somente os planos exclusivos da fase 2, sem depender da paleta."""
from pathlib import Path
import struct
root=Path(__file__).resolve().parent
pack=root.parent/'pack'
known={(t,r) for t,i,r in struct.iter_unpack('<HH128s',(pack/'unidades.bin').read_bytes())}
new={}
for f,s,a,p,z,h,g,b,r in struct.iter_unpack('<I6H32s128s',(root/'antes.bin').read_bytes()):
 t=a&511
 if g!=1 or h or (t,r) in known:continue
 assert z==16
 if t==106:k=200
 elif f<15000:k=201
 elif f<17000:k=202
 elif t in (394,396,398):k=203
 elif f<18000:k=204
 elif t==416:k=205
 elif t>=234:k=206
 else:k=207
 assert new.setdefault((t,r),k)==k
for f,s,a,p,z,h,g,b,r in struct.iter_unpack('<I6H32s128s',(root/'variantes.bin').read_bytes()):
 if g!=1 or h:continue
 t=a&511
 assert z==16
 if 160<=t<=202 and 14000<f<14500:k=201 if t<=170 else 204
 elif 224<=t<=232:k=208
 elif 352<=t<=360:k=209
 else:raise ValueError((f,t))
 assert new.setdefault((t,r),k)==k
with (pack/'unidades2.bin').open('wb') as out:
 for (t,r),k in sorted(new.items()):out.write(struct.pack('<HH128s',t,k,r))
print(len(new))
