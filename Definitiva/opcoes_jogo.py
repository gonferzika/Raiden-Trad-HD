from captura import *
import shutil
name=sys.argv[1]
for classic in (0,1):
 out=D/(name+str(classic))
 out.mkdir()
 for p in D.iterdir():
  if p.suffix in ('.dll','.ini','.exe'):shutil.copy(p,out)
 shutil.copytree(D/'pack',out/'pack')
 run(out.name,True,out,D/'opcoes.txt',2151,'512x448',50,1450,dict(RAIDEN_DEFINITIVE='1',RAIDEN_CLASSIC=str(classic),RAIDEN_AUDIO='HD',RAIDEN_WIDE='0',RAIDEN_TEST_OPTIONS='1'))
 print(out,(out/'preferencias.txt').read_text(),flush=True)
