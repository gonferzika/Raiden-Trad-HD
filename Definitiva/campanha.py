from captura import *
import shutil,hashlib
name=sys.argv[1]
wide=name=='panorama'
out=D/'final'/name
out.mkdir(parents=True,exist_ok=True)
for src in D.iterdir():
 if src.suffix in ('.ini','.exe','.dll','.cfg'):shutil.copy(src,out)
shutil.copytree(D/'pack',out/'pack',dirs_exist_ok=True)
env=dict(os.environ,RAIDEN_HD='1',RAIDEN_DEFINITIVE='1',RAIDEN_WIDE=str(int(wide)),RAIDEN_AUDIO='HD' if wide else 'Original',RAIDEN_AUDIT='1',RAIDEN_MONITOR='1',SNESRECOMP_DUMP_DIR=str(out),SNESRECOMP_APU_MASTER_CLOCK='0')
args=[out/'RaidenTradSNESRecomp.exe','--rom',R/'rom/raiden.sfc','--input-script',R/'build/camp-pad.txt','--script',R/'HD/fase8/final/campanha.txt','--exit-at-frame','110001','--capture-out',out,'--capture-size','800x450' if wide else '512x448','--capture-from','1800','--capture-every','200','--capture-wav',out/'audio.wav']
with (out/'log.txt').open('wb') as f:subprocess.run(args,cwd=out,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
print(name,'OK',flush=True)
