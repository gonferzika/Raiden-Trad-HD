from captura import *
import shutil
dest=D/sys.argv[1]
dest.mkdir()
for p in D.iterdir():
 if p.name=='RaidenTradSNESRecomp.exe' or p.suffix in ('.dll','.ini'):shutil.copy(p,dest)
shutil.copytree(D/'pack',dest/'pack')
shutil.copytree(R/'Laboratorio/fase8/saves',dest/'saves')
seq=['wait 2','forcepoke 1c59 03','forcepoke 1c57 03']
for i in (3,6,9):
 seq.extend([f'loadstate {i}','wait 100','press y 6','wait 210'])
(dest/'teste.txt').write_text('\n'.join(seq)+'\n')
env=dict(os.environ,RAIDEN_HD='1',RAIDEN_DEFINITIVE='1',RAIDEN_LANG='0',RAIDEN_BENCH='1',RAIDEN_TEST_METRICS='1',RAIDEN_WIDE='1',RAIDEN_MONITOR='1',SNESRECOMP_APU_MASTER_CLOCK='0')
with (dest/'teste.log').open('wb') as f:
 subprocess.run([dest/'RaidenTradSNESRecomp.exe','--rom',R/'rom/raiden.sfc','--script','teste.txt','--exit-at-frame','960','--capture-out',dest,'--capture-size','1600x900','--capture-from','100','--capture-every','100'],cwd=dest,env=env,stdout=f,stderr=f,check=True)
print('OK',len(list(dest.glob('frame*.png'))))
