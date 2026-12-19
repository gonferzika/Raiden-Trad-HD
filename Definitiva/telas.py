from captura import *
out=D/'telas'
out.mkdir(exist_ok=True)
last=0
with (out/'script.txt').open('w') as f:
 for n in [200,800,1350,1450,1500,1650,2100]:
  print('wait',n-last,file=f)
  print('dump',f'f{n}',file=f)
  last=n
source=R/'HD'
args=[source/'RaidenTradSNESRecomp.exe','--rom',R/'rom/raiden.sfc','--input-script',D/'opcoes.txt','--script',out/'script.txt','--exit-at-frame','2151','--capture-out',out,'--capture-from','2100','--capture-every','50']
with (out/'log.txt').open('wb') as f:subprocess.run(args,cwd=source,env=dict(os.environ,SNESRECOMP_DUMP_DIR=str(out),SNESRECOMP_APU_MASTER_CLOCK='0'),stdout=f,stderr=subprocess.STDOUT,check=True)
