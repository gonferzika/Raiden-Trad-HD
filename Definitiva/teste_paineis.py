from captura import *
import shutil
dest=D/sys.argv[1]
dest.mkdir()
for p in D.iterdir():
 if p.name=='RaidenTradSNESRecomp.exe' or p.suffix in ('.dll','.ini'):shutil.copy(p,dest)
shutil.copytree(D/'pack',dest/'pack')
shutil.copytree(R/'Laboratorio/fase7/saves',dest/'saves')
shutil.copy(R/'Laboratorio/fase2/saves/save8.sav',dest/'saves/save10.sav')
seq=['wait 2','loadstate 5','wait 20','poke af 03','press b 85','wait 15','poke af 84','press b 90','wait 15','loadstate 10','forcepoke 1c59 03','wait 165','press y 6','wait 210']
(dest/'teste.txt').write_text('\n'.join(seq)+'\n')
env=dict(os.environ,RAIDEN_HD='1',RAIDEN_DEFINITIVE='1',RAIDEN_LANG='0',RAIDEN_WIDE='1',RAIDEN_TEST_METRICS='1',SNESRECOMP_APU_MASTER_CLOCK='0')
with (dest/'teste.log').open('wb') as f:
 subprocess.run([dest/'RaidenTradSNESRecomp.exe','--rom',R/'rom/raiden.sfc','--script','teste.txt','--exit-at-frame','610','--capture-out',dest,'--capture-size','1600x900','--capture-from','20','--capture-every','40'],cwd=dest,env=env,stdout=f,stderr=f,check=True)
if len(sys.argv)==2:run(dest/'dupla',True,dest,D/'dupla.txt',2551,'1600x900',100,2250,dict(RAIDEN_DEFINITIVE='1',RAIDEN_WIDE='1',RAIDEN_LANG='0'))

