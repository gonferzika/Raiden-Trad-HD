from auditar import *
# Match the original tile number AND planar data. The palette remains live.
def build():
 atlas={}
 for r in csv.DictReader(open(root/'referencia.csv')):
  atlas.setdefault((int(r['tile']),r['key']),int(r['index']))
 seen=set()
 with (root.parent/'pack'/'unidades.bin').open('wb') as f:
  for r in struct.iter_unpack('<I6H32s128s',(root/'antes.bin').read_bytes()):
   o=Entry(*r)
   if o.hd or (o.t,o.raw) in seen:continue
   seen.add((o.t,o.raw))
   f.write(struct.pack('<HH128s',o.t,atlas[o.t,o.key],o.raw))
  # Diagonal chassis appears if ground units survive the beach bomb.
  extra={292:'13448e91385e',294:'80d5e7a35bb6',296:'e11a0b4aeab6',298:'21950c7a4b94'}
  for r in struct.iter_unpack('<I6H32s128s',(root/'diagonais.bin').read_bytes()):
   o=Entry(*r)
   if extra.get(o.t)!=o.key:continue
   f.write(struct.pack('<HH128s',o.t,154+(o.t-292)//2,o.raw))
   del extra[o.t]
   seen.add((o.t,o.raw))
  assert not extra
 print(len(seen))
if __name__=='__main__':build()
