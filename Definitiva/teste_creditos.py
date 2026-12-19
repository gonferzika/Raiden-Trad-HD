from captura import *
import shutil
out=D/sys.argv[1]
out.mkdir()
hd=len(sys.argv)>2
for p in D.iterdir():
 if p.name=='RaidenTradSNESRecomp.exe' or p.suffix in ('.dll','.ini'):shutil.copy(p,out)
if hd:shutil.copytree(D/'pack',out/'pack')
(out/'saves').mkdir()
shutil.copy(R/'Laboratorio/fase8/saves/savequick.sav',out/'saves')
if hd:shutil.copy(D/'StaffRef/saves/save1.sav',out/'saves')
(out/'fim.txt').write_text('wait 2\nloadstate 1\nwait 3200\n' if hd else 'wait 2\nloadstate 12\nwait 1150\nsavestate 1\nwait 2300\ndump staff\nwait 4200\n')
env=dict(os.environ,RAIDEN_HD=str(int(hd)),RAIDEN_DEFINITIVE=str(int(hd)),RAIDEN_LANG=sys.argv[2] if hd else '1',SNESRECOMP_APU_MASTER_CLOCK='0',SNESRECOMP_DUMP_DIR=str(out))
with (out/'teste.log').open('wb') as f:
 subprocess.run([out/'RaidenTradSNESRecomp.exe','--rom',R/'rom/raiden.sfc','--script','fim.txt','--exit-at-frame',sys.argv[3] if len(sys.argv)>3 else '3101' if hd else '6801','--capture-out',out,'--capture-size','1024x896' if hd else '256x224','--capture-from','100','--capture-every','100'],cwd=out,env=env,stdout=f,stderr=f,check=True)

