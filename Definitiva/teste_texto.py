from captura import *
import shutil
dest=D/sys.argv[1]
dest.mkdir()
for p in D.iterdir():
 if p.name=='RaidenTradSNESRecomp.exe' or p.suffix in ('.dll','.ini'):shutil.copy(p,dest)
shutil.copytree(D/'pack',dest/'pack')
shutil.copytree(R/'Laboratorio/fase8/saves',dest/'saves')
shutil.copy(R/'Laboratorio/saves/save3.sav',dest/'saves')
(dest/'teste.txt').write_text('wait 2\nloadstate 3\nwait 170\nloadstate 12\nwait 3000\n')
env=dict(os.environ,RAIDEN_HD='1',RAIDEN_DEFINITIVE='1',RAIDEN_LANG='0',SNESRECOMP_APU_MASTER_CLOCK='0')
with (dest/'fim.log').open('wb') as f:subprocess.run([dest/'RaidenTradSNESRecomp.exe','--rom',R/'rom/raiden.sfc','--script','teste.txt','--exit-at-frame','3001','--capture-out',dest,'--capture-size','512x448','--capture-from','100','--capture-every','100'],cwd=dest,env=env,stdout=f,stderr=f,check=True)
run(dest/'over',True,dest,D/'semtiros.txt',4251,'512x448',100,3200,dict(RAIDEN_DEFINITIVE='1',RAIDEN_LANG='0'))
