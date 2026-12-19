from pathlib import Path
import os,sys,subprocess
D=Path(__file__).resolve().parent
R=D.parent
def run(name,hd=False,source=R/'HD',pad=R/'build/camp-pad.txt',end=2401,size='256x224',step=50,start=50,extra=None):
 out=D/name
 out.mkdir(parents=True,exist_ok=True)
 env=dict(os.environ,RAIDEN_HD=str(int(hd)),SNESRECOMP_APU_MASTER_CLOCK='0',**(extra or {}))
 args=[source/'RaidenTradSNESRecomp.exe','--rom',R/'rom/raiden.sfc','--input-script',pad,'--exit-at-frame',str(end),'--capture-out',out,'--capture-size',size,'--capture-from',str(start),'--capture-every',str(step),'--capture-wav',out/'audio.wav']
 with (out/'log.txt').open('wb') as f:subprocess.run(args,cwd=source,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
if __name__=='__main__':run(*sys.argv[1:])
