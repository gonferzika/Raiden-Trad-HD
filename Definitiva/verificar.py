from captura import *
import numpy as np
import gzip,hashlib,json,wave
from PIL import Image
def digest(path):
 with (path.open('rb') if path.is_file() else gzip.open(str(path)+'.gz','rb')) as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def check_sound(a,b,reference=None):
 total=0;peak=0;energy=0.;base=0.;checks=0
 with wave.open(str(a)) as orig,wave.open(str(b)) as hd:
  assert orig.getparams()==hd.getparams()
  assert orig.getframerate()==48000 and orig.getsampwidth()==orig.getnchannels()==2
  if reference:assert digest(a)==digest(reference)
  while True:
   raw=orig.readframes(480000)
   if not raw:break
   x=np.frombuffer(raw,'<i2').astype('float32')
   y=np.frombuffer(hd.readframes(480000),'<i2').astype('float32')
   assert x.size==y.size
   total+=len(x)//2;peak=max(peak,float(np.abs(y).max()))
   base+=float(np.sum(x*x,dtype='float64'));energy+=float(np.sum(y*y,dtype='float64'))
   # Measure timing of rapid envelope changes on a 1 ms grid.
   n=x.size//96*96
   if n<96000 or np.max(np.abs(x))<200:continue
   def flux(x):return np.diff(np.mean(np.abs(x[:n].reshape(-1,96)),axis=1))
   u,v=flux(x),flux(y)
   lag=int(np.argmax([np.sum(u[12:-12]*v[12+k:len(v)-12+k]) for k in range(-10,11)]))-10
   assert lag==0,(total,lag)
   checks+=1
 assert 0<peak<=30000 and energy!=base and checks>0
 return dict(amostras=total,pico=peak,rms_dbfs=round(float(10*np.log10(energy/(2*total*32768**2))),3),ganho_db=round(float(10*np.log10(energy/base)),3),janelas_sem_atraso=checks)
def package():
 for folder in ['Entrega Windows','Entrega original']:
  folder=D/folder/'Raiden Trad HD'
  game=folder/'Jogo'
  assert digest(folder/'Iniciar.exe')==digest(D/'Iniciar.exe')
  assert digest(game/'RaidenTradSNESRecomp.exe')==digest(D/'RaidenTradSNESRecomp.exe')
  assert '"event":"exit","frame":2601' in (game/'prova.log').read_text(errors='replace')
  assert len(list((game/'Prova').glob('frame*.png')))==51
  assert digest(game/'raiden.sfc')==digest(R/'rom/raiden.sfc')
 def wav(name):return D/name/'Raiden Trad HD/Jogo/Prova/audio.wav'
 return check_sound(wav('Entrega original'),wav('Entrega Windows'))
def laboratory():
 lab=D/'final/ensaios/Laboratorio'
 results=[]
 for i,n in enumerate([12,9,9,10,12,12,12,12],1):
  sub=lab if i==1 else lab/f'fase{i}'
  logs=list(sub.glob('Auditoria/*/eventos.csv'))
  assert len(logs)==n,(i,len(logs))
  for p in logs:
   a=p.read_text(encoding='utf-8-sig').splitlines()[-1].split(';')
   assert a[:2]==['fim','193'] and a[3:6]==['0']*3,(i,p,a)
  assert len(list(sub.glob('HD*-*.png')))==n,i
  assert digest(sub/'RaidenTradSNESRecomp.exe')==digest(D/'RaidenTradSNESRecomp.exe')
  results.append(n)
 return results
def campaigns():
 ref=R/'HD/fase8/final'
 data={}
 for folder in [D/'final/classico',D/'final/panorama']:
  assert '"event":"exit","frame":110001' in (folder/'log.txt').read_text(errors='replace')
  assert digest(folder/'RaidenTradSNESRecomp.exe')==digest(D/'RaidenTradSNESRecomp.exe')
  for p in (D/'pack').iterdir():
   if p.is_file(): assert digest(p)==digest(folder/'pack'/p.name)
  for n in range(93400,110000,50):
   for ext in ['wram.bin','vram.bin','oam.bin','cgram.bin','regs.json','info.json','dma.tsv','ppuw.tsv','apu.tsv']:
    f=f'f{n}.{ext}'
    if ext=='apu.tsv':
     with gzip.open(ref/(f+'.gz')) as raw: h=hashlib.file_digest(raw,'sha256').hexdigest()
    else:h=digest(ref/f)
    assert h==digest(folder/f),(folder,f)
  with gzip.open(ref/'auditoria.bin.gz') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==digest(folder/'auditoria.bin')
  event,=folder.glob('Auditoria/*/eventos.csv')
  last=event.read_text(encoding='utf-8-sig').splitlines()[-1].split(';')
  assert last[:6]==['fim','110001','2796286','0','0','0'],last
  count=0
  for frame in range(1800,110001,200):
   with Image.open(folder/f'frame_{frame:06}.png') as im:
    assert im.size==((800,450) if folder.name=='panorama' else (512,448))
    im.verify();count+=1
  data[folder.name]=dict(quadros=110001,estados=332,ocorrencias=int(last[2]),sem_hd=int(last[3]),imagens=count)
 data['audio']=check_sound(D/'final/classico/audio.wav',D/'final/panorama/audio.wav',ref/'audio.wav')
 return data
if __name__=='__main__':
 data=dict(pacote=package(),laboratorio=laboratory(),campanhas=campaigns(),sha256=digest(D/'Raiden-Trad-HD-Windows.zip'))
 (D/'resultados.json').write_text(json.dumps(data,indent=2))
 print(data)
