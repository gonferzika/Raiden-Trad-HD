from captura import *
import shutil
base=D/'final/ensaios'
lab=base/'Laboratorio'
lab.mkdir(parents=True,exist_ok=True)
shutil.copy(R/'Laboratorio/laboratorio.py',lab)
for sub in ['pack','efeitos']:
 (base/'HD'/sub).mkdir(parents=True,exist_ok=True)
for p in (D/'pack').iterdir():
 if p.is_file():shutil.copy(p,base/'HD/pack')
shutil.copy(R/'HD/efeitos/efeitos.txt',base/'HD/efeitos')
(base/'rom').mkdir(exist_ok=True)
shutil.copy(R/'rom/raiden.sfc',base/'rom')
for i in range(1,9):
 sub='' if i==1 else 'fase'+str(i)
 dest=lab/sub
 (dest/'pack').mkdir(parents=True,exist_ok=True)
 for p in D.iterdir():
  if p.suffix in ('.exe','.dll','.ini'):shutil.copy(p,dest)
 shutil.copytree(R/'Laboratorio'/sub/'saves',dest/'saves',dirs_exist_ok=True)
 args=[sys.executable,lab/'laboratorio.py','--test']
 if sub:args.append('--'+sub)
 env=dict(os.environ,RAIDEN_DEFINITIVE='1',RAIDEN_AUDIO='HD',RAIDEN_MONITOR='1')
 with (base/f'teste{i}.log').open('wb') as f:
  subprocess.run(args,cwd=lab,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
 print(i,'OK',flush=True)
