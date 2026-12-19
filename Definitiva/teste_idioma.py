from captura import *
import shutil
root=D/sys.argv[1]
root.mkdir()
for p in D.iterdir():
 if p.name== 'RaidenTradSNESRecomp.exe' or p.suffix in ('.dll','.ini'):shutil.copy(p,root)
shutil.copytree(D/'pack',root/'pack')
for lang in map(int,sys.argv[2:]):
 d=root/str(lang)
 run(d,True,root,D/'opcoes.txt',2001,'512x448',100,800,dict(RAIDEN_DEFINITIVE='1',RAIDEN_AUDIO='HD',RAIDEN_CLASSIC=str(lang%2),RAIDEN_LANG=str(lang),RAIDEN_TEST_OPTIONS='1'))
 for file in ['visual.png','ajustes.png','preferencias.txt']:(root/file).replace(d/file)
 prefs=list(map(int,(d/'preferencias.txt').read_text().split()))
 assert prefs==[0,1,1,1-lang%2,(lang+1)%10],prefs
 print(lang,'OK',flush=True)
