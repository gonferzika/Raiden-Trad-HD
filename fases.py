from pathlib import Path
fs=sorted(Path('build/dumps').glob('voo*.wram.bin'),key=lambda x:len(x.name)+int(x.name[3:-9]))
print(fs[-1])
for i,v in enumerate(zip(*(f.read_bytes() for f in fs))):
 if i<8192 and v[0] in (0,1) and len(set(v))==2 and v[-1]==v[0]+1 and sorted(v)==list(v) and v[5]==v[0]: print(hex(i),v)
