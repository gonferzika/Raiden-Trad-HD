from pathlib import Path
import hashlib,json,wave,sys
root=Path('build')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def report(name):
 log=(root/(name+'.log')).read_text()
 for line in log.splitlines():
  if line.startswith('{"snesrecomp_processor":{"processor":"S-CPU"'):print(name,json.loads(line)['snesrecomp_processor']['native_percent'])
  if 'frame service:' in line:print(line)
 f=root/(name+'.wav')
 with wave.open(str(f)) as w:
  assert w.getnframes()>5000000
  print(w.getparams())
 frames={p.name:sha(p) for p in (root/name).glob('*.png')}
 assert len(frames)==67
 return frames,sha(f)
ref,sound=report('referencia2')
for name in sys.argv[1:]:
 frames,audio=report(name)
 dif=[p for p in ref if frames.get(p)!=ref[p]]
 print('Divergências visuais:',len(dif),dif[:3], 'WAV idêntico:',sound==audio)
 if dif or sound!=audio:sys.exit(1)
