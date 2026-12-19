from captura import *
import shutil
dest=D/sys.argv[1]
dest.mkdir()
for p in D.iterdir():
 if p.name=='RaidenTradSNESRecomp.exe' or p.suffix in ('.dll','.ini'):shutil.copy(p,dest)
shutil.copytree(D/'pack',dest/'pack')
env=dict(os.environ,RAIDEN_HD='1',RAIDEN_DEFINITIVE='1',RAIDEN_LANG='0',SNESRECOMP_APU_MASTER_CLOCK='0')
with (dest/'teste.log').open('wb') as f:
 subprocess.run([dest/'RaidenTradSNESRecomp.exe','--rom',R/'rom/raiden.sfc','--input-script',R/'build/camp-pad.txt','--script',R/'HD/bot.txt','--exit-at-frame','7501','--capture-out',dest,'--capture-size','512x448','--capture-from','4600','--capture-every','10'],cwd=dest,env=env,stdout=f,stderr=f,check=True)
print('OK',len(list(dest.glob('frame*.png'))))
