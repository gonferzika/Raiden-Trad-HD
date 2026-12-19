from captura import *
import shutil
dest=D/sys.argv[1]
dest.mkdir()
for p in D.iterdir():
 if p.name=='RaidenTradSNESRecomp.exe' or p.suffix in ('.dll','.ini'):shutil.copy(p,dest)
shutil.copytree(D/'pack',dest/'pack')
(dest/'saves').mkdir()
shutil.copy(R/'Laboratorio/fase2/saves/save8.sav',dest/'saves/save1.sav')
seq=['wait 2','loadstate 1','poke af 84','poke 101a 04','press down 10','press right 12','press b 92','poke af 03','poke 1019 01','wait 24','press y 6','press b 118','wait 40']
(dest/'teste.txt').write_text('\n'.join(seq)+'\n')
env=dict(os.environ,RAIDEN_HD='1',RAIDEN_DEFINITIVE='1',RAIDEN_LANG='0',RAIDEN_WIDE='1',RAIDEN_MONITOR='1',RAIDEN_TEST_METRICS='1',RAIDEN_TRACE_WAVE='1',SNESRECOMP_APU_MASTER_CLOCK='0')
with (dest/'teste.log').open('wb') as f:
 subprocess.run([dest/'RaidenTradSNESRecomp.exe','--rom',R/'rom/raiden.sfc','--script','teste.txt','--exit-at-frame','150','--capture-out',dest,'--capture-size','1600x900','--capture-from','49','--capture-every','88'],cwd=dest,env=env,stdout=f,stderr=f,check=True)
# Compare every opaque pixel of each original 16x16 item with the 3x HUD.
from PIL import Image
for frame,item,missile in [(49,'ae4aecea0ab1575c','13d095a66d5dfe43'),(137,'accbaa73b3a99812','e6dd07402a95d3d1')]:
 shot=Image.open(dest/f'frame_{frame:06}.png').convert('RGB')
 for key,y in [(item,563),(missile,657)]:
  sprite=Image.open(R/'Graficos/objetos'/f'{key}.png').convert('RGBA')
  for j in range(16):
   for i in range(16):
    color=sprite.getpixel((i,j))
    if not color[3]:continue
    for u in range(3):
     for v in range(3):
      assert shot.getpixel((1350+3*i+u,y+3*j+v))==color[:3],(frame,key,i,j)
  print(key,'OK')
