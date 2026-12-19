from captura import *
import shutil
dest=D/sys.argv[1]
dest.mkdir()
for p in D.iterdir():
 if p.name=='RaidenTradSNESRecomp.exe' or p.suffix in ('.dll','.ini'):shutil.copy(p,dest)
shutil.copytree(D/'pack',dest/'pack')
shutil.copytree(R/'Laboratorio/fase7/saves',dest/'saves')
seq=['wait 2','forcepoke 1c59 03','forcepoke 1c57 03','loadstate 4','wait 100','press y 6','wait 210']
(dest/'teste.txt').write_text('\n'.join(seq)+'\n')
env=dict(os.environ,RAIDEN_WIDE='1',RAIDEN_HD='1',RAIDEN_MONITOR='1',RAIDEN_DEFINITIVE='1',RAIDEN_LANG='0',SNESRECOMP_APU_MASTER_CLOCK='0',SNESRECOMP_DUMP_DIR=str(dest))
with (dest/'teste.log').open('wb') as f:
 subprocess.run([dest/'RaidenTradSNESRecomp.exe','--rom',R/'rom/raiden.sfc','--script','teste.txt','--exit-at-frame','209','--capture-out',dest,'--capture-size','1600x900','--capture-from','200','--capture-every','200'],cwd=dest,env=env,stdout=f,stderr=f,check=True)
