from captura import *
import shutil
dest=D/sys.argv[1]
dest.mkdir()
for p in D.iterdir():
 if p.name=='RaidenTradSNESRecomp.exe' or p.suffix in ('.dll','.ini'):shutil.copy(p,dest)
shutil.copytree(D/'pack',dest/'pack')
(dest/'saves').mkdir()
stages=[(4,8,9),(3,6,8),(3,5,8),(2,5,7),(3,6,8),(4,5,8),(4,6,9),(3,6,9)]
seq=['wait 2','forcepoke 1c59 03','forcepoke 1c57 03']
idx=0
for stage in ([4,5,8] if sys.argv[2]=='boss' else range(int(sys.argv[2]),int(sys.argv[2])+4)):
 root=R/'Laboratorio'
 if stage>1:root=root/f'fase{stage}'
 for slot in (([5] if stage==5 else stages[stage-1][-1:]) if sys.argv[2]=='boss' else stages[stage-1]):
  idx+=1
  shutil.copyfile(root/f'saves/save{slot}.sav',dest/('saves/savequick.sav' if idx==12 else f'saves/save{idx}.sav'))
  seq.extend([f'loadstate {idx}','wait 100','press y 6','wait 210'])
(dest/'teste.txt').write_text('\n'.join(seq)+'\n')
env=dict(os.environ,RAIDEN_HD='1',RAIDEN_DEFINITIVE='1',RAIDEN_LANG='0',RAIDEN_BENCH='1',RAIDEN_WIDE='1',RAIDEN_MONITOR='1',SNESRECOMP_APU_MASTER_CLOCK='0')
with (dest/'teste.log').open('wb') as f:
 subprocess.run([dest/'RaidenTradSNESRecomp.exe','--rom',R/'rom/raiden.sfc','--script','teste.txt','--exit-at-frame',str(318*idx+4),'--capture-out',dest,'--capture-size','1600x900','--capture-from','200','--capture-every','318'],cwd=dest,env=env,stdout=f,stderr=f,check=True)
print('OK',len(list(dest.glob('frame*.png'))))
