from pathlib import Path
import subprocess,tempfile,zipfile,hashlib
D=Path(__file__).resolve().parent
rom=(D.parent/'rom/raiden.sfc').read_bytes()
with tempfile.TemporaryDirectory(dir=D) as folder:
 t=Path(folder)
 with zipfile.ZipFile(D/'Raiden-Trad-HD-v1.0.1-Windows-x64.zip') as z:
  assert len(z.namelist())==249
  assert not any(n.lower().endswith(('.sfc','.smc','.rom','.state','.sav','.zip','rom.cfg')) for n in z.namelist())
  z.extractall(t)
 root=t/'Raiden Trad HD'
 game=root/'Jogo'
 for line in (root/'SHA256.txt').read_text().splitlines():
  digest,n=line.split('  ',1)
  data=(root/n).read_bytes()
  assert hashlib.sha256(data).hexdigest()==digest and rom not in data,n
 def run(*args,code=0):
  p=subprocess.run([root/'Iniciar.exe',*args],cwd=root,timeout=180)
  assert p.returncode==code,(p.returncode,(root/'falha.txt').read_text() if (root/'falha.txt').exists() else '')
 dest=game/'raiden.sfc'
 bad=t/'bad.sfc'
 bad.write_bytes(bytes(len(rom)))
 run('--importar',bad,code=1)
 assert not dest.exists()
 for name,data in [('teste.sfc',rom),('teste.smc',bytes(512)+rom),('teste.zip',rom)]:
  src=t/name
  if name.endswith('zip'):
   with zipfile.ZipFile(src,'w',zipfile.ZIP_DEFLATED) as z:z.writestr('subdir/Raiden Trad (USA).sfc',rom)
  else:src.write_bytes(data)
  if dest.exists():dest.unlink()
  run('--importar',src)
  assert dest.read_bytes()==rom
  src.unlink()
 for i in range(1,9):
  name=f'fase{i}.state'
  assert (game/'pack'/name).read_bytes()==(D/'pack'/name).read_bytes()
 print('ROM, imports, stages OK',flush=True)
 run('--teste')
 frames=list((game/'Prova').glob('frame*.png'))
 assert len(frames)>=45 and (game/'Prova/audio.wav').stat().st_size>100000
 print('Bot, audio, frames OK',len(frames))
