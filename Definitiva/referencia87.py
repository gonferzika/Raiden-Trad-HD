from captura import *
import shutil
work=D/'original87'
work.mkdir(exist_ok=True)
for name in ['RaidenTradSNESRecomp.exe','keybinds.ini','libzlib.dll','SDL3.dll']:
 shutil.copy(R/'HD'/name,work)
(work/'config.ini').write_text((D/'config.ini').read_text().replace('[Graphics]','[Graphics]\nDisplayAspect = 8:7'))
run('original87',False,work,end=2601,start=100)
