from captura import *
import shutil
dest=D/sys.argv[1]
dest.mkdir()
for p in D.iterdir():
 if p.name=='RaidenTradSNESRecomp.exe' or p.suffix in ('.dll','.ini'):shutil.copy(p,dest)
shutil.copytree(D/'pack',dest/'pack')
shutil.copytree(R/'Laboratorio/saves',dest/'saves')
(dest/'teste.txt').write_text('wait 2\nloadstate 3\nwait 45\npress left 22\nwait 10\npress right 34\nwait 10\nloadstate 6\nwait 45\npress left 20\nwait 10\npress right 30\nwait 20\nloadstate 9\nwait 45\npress left 20\nwait 10\npress right 30\nwait 20\n')
env=dict(os.environ,RAIDEN_HD='1',RAIDEN_DEFINITIVE='1',RAIDEN_LANG='0',SNESRECOMP_APU_MASTER_CLOCK='0')
with (dest/'teste.log').open('wb') as f:
 subprocess.run([dest/'RaidenTradSNESRecomp.exe','--rom',R/'rom/raiden.sfc','--script','teste.txt','--exit-at-frame','361','--capture-out',dest,'--capture-size','1024x896','--capture-from','10','--capture-every','10'],cwd=dest,env=env,stdout=f,stderr=f,check=True)
print('OK',len(list(dest.glob('frame*.png'))))
