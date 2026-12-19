from captura import *
import shutil
dest=D/sys.argv[1]
dest.mkdir()
for p in D.iterdir():
 if p.name=='RaidenTradSNESRecomp.exe' or p.suffix in ('.dll','.ini'):shutil.copy(p,dest)
shutil.copytree(D/'pack',dest/'pack')
(dest/'vazio.txt').write_text('1 -\n')
run(dest/'fases',True,dest,dest/'vazio.txt',1601,'512x448',50,100,dict(RAIDEN_DEFINITIVE='1',RAIDEN_OPEN_MENU='1',RAIDEN_TEST_STAGES='1',RAIDEN_LANG='0'))
print([l for l in (dest/'fases/log.txt').read_text(errors='ignore').splitlines() if '[STAGE]' in l],flush=True)
run(dest/'opcoes',True,dest,D/'opcoes.txt',2001,'512x448',50,1450,dict(RAIDEN_DEFINITIVE='1',RAIDEN_LANG='0',RAIDEN_TEST_OPTIONS='1'))

