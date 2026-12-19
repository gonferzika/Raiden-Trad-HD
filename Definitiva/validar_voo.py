from pathlib import Path
from PIL import Image,ImageChops
import hashlib,statistics,zipfile,re
D=Path(__file__).resolve().parent
def bench(name):
 s=(D/name/'teste.log').read_text(errors='ignore')
 trace=[tuple(map(int,line.split())) for line in re.findall(r'^BENCH (\d+ [01] \d+ \d+)$',s,re.M)]
 # Exclude samples taken at PNG capture and immediately following it.
 frames=[(ns/1e6,fx/1e6) for f,wave,ns,fx in trace if wave and f%100>1]
 assert len(frames)>=320,len(frames)
 t=sorted(a for a,b in frames)
 print(name,len(frames),'median/p95/wave',round(statistics.median(t),2),round(t[int(.95*len(t))],2),round(statistics.median(b for a,b in frames),2))
 return statistics.median(t)
if __name__=='__main__':
 assert bench('Medir8A')>bench('Medir8Final')
 for name in ['Medir8Final','PainelFinal','EstacaoFinal','VooFinal']:
  assert (D/name/'RaidenTradSNESRecomp.exe').read_bytes()==(D/'RaidenTradSNESRecomp.exe').read_bytes()
 for p in (D/'Medir8Final').glob('frame*.png'):
  shot=Image.open(p).convert('RGB').crop((288,2,1312,898))
  old=Image.open(D/'Medir8C'/p.name).convert('RGB').crop((288,2,1312,898))
  assert ImageChops.difference(shot,old).getbbox() is None,p
 panel=(D/'PainelFinal/teste.log').read_text(errors='ignore')
 records=[tuple(map(int,line.split())) for line in re.findall(r'^METER (\d+ \d+ \d+ \d+ \d+ \d+ \d+)$',panel,re.M)]
 assert {3,132}<=set(r[6] for r in records)
 windows=0
 for i in range(59,len(records)):
  if records[i][0]-records[i-59][0]!=59:continue
  assert records[i][2]==sum(r[1] for r in records[i-59:i+1])
  windows+=1
 assert windows>200
 print('DPS verified',windows)
 assert (D/'PainelFinal/dupla/frame_002550.png').exists()
 log=next((D/'EstacaoFinal/Auditoria').glob('*/eventos.csv')).read_text().splitlines()[-1].split(';')
 assert log[0]=='fim' and int(log[2])>20000 and log[3:6]==['0']*3,log
 print('Station',log[2])
 for scene,count in [('a',36),('b',26)]:
  data=[(D/f'VooFinal/{scene}{n}.wram.bin').read_bytes() for n in range(count)]
  def word(a,j):return int.from_bytes(a[j:j+2],'little')
  assert all(word(b,0x17)-word(b,0x1d)==0x700 for b in data)
  assert all(word(b,0x1002)-word(b,0x17)==(167 if scene=='a' else 161) for b in data)
  if scene=='a':assert data[32][0x1c78]==0 and data[0][0x1c78]==255
  else:assert any(word(b,0x1057)==600 for b in data)
 print('Stage 6 OK')
 live=D/'Raiden Trad HD'
 with zipfile.ZipFile(D/'Raiden-Trad-HD-Windows.zip') as z:
  for row in z.read(live.name+'/SHA256.txt').decode().splitlines():
   digest,name=row.split('  ',1)
   raw=z.read(live.name+'/'+name)
   assert hashlib.sha256(raw).hexdigest()==digest
   if name not in ('Jogo/config.ini','Jogo/keybinds.ini'):assert raw==(live/name).read_bytes()
 print('Zip OK')
