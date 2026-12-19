from captura import *
import shutil
dest=D/sys.argv[1]
dest.mkdir()
for p in D.iterdir():
 if p.name=='RaidenTradSNESRecomp.exe' or p.suffix in ('.dll','.ini'):shutil.copy(p,dest)
shutil.copytree(D/'pack',dest/'pack')
(dest/'saves').mkdir()
for i in (1,2):
 shutil.copyfile(R/('Laboratorio/saves/save9.sav' if i==1 else 'Laboratorio/fase2/saves/save8.sav'),dest/f'saves/save{i}.sav')
for stage,mode in [(2,'classic'),(1,'classic'),(2,'hd')]:
 folder=dest/f'{mode}{stage}'
 folder.mkdir()
 count=12 if stage==2 else 5
 script=f'wait 2\nloadstate {stage}\nforcepoke 1c59 03\nforcepoke 1c57 03\nwait 15\n'
 for n in range(count):
  script+=f'dump b{n}_0\npress y 6\nwait 65\ndump b{n}_1\nwait 50\ndump b{n}_2\nwait 55\ndump b{n}_3\nwait 40\n'
 (dest/'teste.txt').write_text(script)
 env=dict(os.environ,RAIDEN_HD='1',RAIDEN_DEFINITIVE='1',RAIDEN_LANG='0',RAIDEN_TRACE_WAVE='1',RAIDEN_CLASSIC=str(int(mode=='classic')),SNESRECOMP_APU_MASTER_CLOCK='0',SNESRECOMP_DUMP_DIR=str(folder))
 with (folder/'teste.log').open('wb') as f:
  subprocess.run([dest/'RaidenTradSNESRecomp.exe','--rom',R/'rom/raiden.sfc','--script','teste.txt','--exit-at-frame',str(20+count*216),'--capture-out',folder,'--capture-size','512x448','--capture-from','20','--capture-every','54'],cwd=dest,env=env,stdout=f,stderr=f,check=True)
 print(folder,flush=True)
