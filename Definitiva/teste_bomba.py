from captura import *
import shutil
dest=D/sys.argv[1]
dest.mkdir()
for p in D.iterdir():
 if p.name=='RaidenTradSNESRecomp.exe' or p.suffix in ('.dll','.ini'):shutil.copy(p,dest)
shutil.copytree(D/'pack',dest/'pack')
shutil.copytree(R/'Laboratorio/saves',dest/'saves')
(dest/'teste.txt').write_text('wait 2\nloadstate 9\nforcepoke 1c59 03\nwait 15\npress y 6\nwait 210\npress y 6\nwait 220\nloadstate 4\nwait 24\npress y 6\nwait 200\nloadstate 3\nwait 160\n')
env=dict(os.environ,RAIDEN_HD='1',RAIDEN_DEFINITIVE='1',RAIDEN_LANG='0',RAIDEN_TRACE_WAVE='1',SNESRECOMP_APU_MASTER_CLOCK='0')
with (dest/'teste.log').open('wb') as f:
 subprocess.run([dest/'RaidenTradSNESRecomp.exe','--rom',R/'rom/raiden.sfc','--script','teste.txt','--exit-at-frame','835','--capture-out',dest,'--capture-size','512x448','--capture-from','5','--capture-every',sys.argv[2]],cwd=dest,env=env,stdout=f,stderr=f,check=True)
print('OK',len(list(dest.glob('frame*.png'))))
