from captura import *
import shutil
dest=D/sys.argv[1]
dest.mkdir()
for p in D.iterdir():
 if p.name=='RaidenTradSNESRecomp.exe' or p.suffix in ('.dll','.ini'):shutil.copy(p,dest)
shutil.copytree(D/'pack',dest/'pack')
shutil.copytree(R/'Laboratorio/fase6/saves',dest/'saves')
seq=['wait 2','loadstate 1','forcepoke 1c57 03']
for i in range(36):
 seq.extend(['wait 50',f'dump a{i}'])
seq+=['loadstate 7']
for i in range(26):
 seq.extend(['wait 50',f'dump b{i}'])
(dest/'teste.txt').write_text('\n'.join(seq)+'\n')
env=dict(os.environ,RAIDEN_HD='1',RAIDEN_DEFINITIVE='1',RAIDEN_LANG='0',SNESRECOMP_APU_MASTER_CLOCK='0',SNESRECOMP_DUMP_DIR=str(dest))
with (dest/'teste.log').open('wb') as f:
 subprocess.run([dest/'RaidenTradSNESRecomp.exe','--rom',R/'rom/raiden.sfc','--script','teste.txt','--exit-at-frame','3121','--capture-out',dest,'--capture-size','512x448','--capture-from','50','--capture-every','50'],cwd=dest,env=env,stdout=f,stderr=f,check=True)

