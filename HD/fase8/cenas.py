from capturar import *
CENAS8=[94300,95000,96000,97300,98700,99900,101000,102000,103000,104800,106000,107300]
if __name__=='__main__':
 out=HERE/'cenas'
 out.mkdir(exist_ok=True)
 script=['wait 2250','forcepoke 1c57 03']
 prev=2252
 for i,f in enumerate(CENAS8,1):
  script.extend([f'wait {f-prev}',f'savestate {i}'])
  prev=f+2
 (out/'estados.txt').write_text('\n'.join(script)+'\n')
 for f in HD.iterdir():
  if f.name==EXE or f.suffix in ('.dll','.ini','.cfg'):shutil.copy(f,out)
 with (out/'execucao.log').open('wb') as log:
  subprocess.run([out/EXE,'--rom',ROOT/'rom/raiden.sfc','--input-script',ROOT/'build/camp-pad.txt','--script',out/'estados.txt','--exit-at-frame','107400','--capture-from','107390','--capture-out',out,'--capture-every','10'],env=dict(os.environ,RAIDEN_HD='0',SNESRECOMP_APU_MASTER_CLOCK='0'),cwd=out,stdout=log,stderr=subprocess.STDOUT,check=True)
