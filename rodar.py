import os,subprocess,pathlib,sys
p=pathlib.Path('build').resolve()
os.chdir(p)
env=dict(os.environ,SNESRECOMP_APU_MASTER_CLOCK='0')
name,exe=sys.argv[1:3]
if name=='perfil':env.update(SNESRECOMP_TIER2_CAPTURE='1',SNESRECOMP_TIER2_MANIFEST=str(p/'perfil.json'),SNESRECOMP_TIER2_JOURNAL=str(p/'perfil.jsonl'))
with open(name+'.log','w') as f:
 subprocess.run([exe+'.exe','--rom','../rom/raiden.sfc','--capture-out',name,'--capture-size','320x240','--capture-every','100','--capture-wav',name+'.wav','--input-script','fase.txt','--exit-at-frame','6601'],env=env,stdout=f,stderr=f,check=True)
