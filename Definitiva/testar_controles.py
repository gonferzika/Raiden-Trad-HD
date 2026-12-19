from captura import *
import shutil
name=sys.argv[1]
work=D/name
work.mkdir()
for file in D.iterdir():
 if file.suffix in ('.dll','.ini','.exe') and file.name!='Iniciar.exe':shutil.copy(file,work)
shutil.copytree(D/'pack',work/'pack')
(work/'start.txt').write_text('1350 START\n1365 -\n1600 START\n1615 -\n1850 START\n1865 -\n')
run(name,True,work,pad=work/'start.txt',end=2801,size='512x448',step=100,start=100,extra=dict(RAIDEN_DEFINITIVE='1',RAIDEN_OPEN_MENU='1',RAIDEN_TEST_INPUT='1',RAIDEN_CLASSIC='1'))
print([s for s in (work/'log.txt').read_text(errors='ignore').splitlines() if 'PADTEST' in s])
