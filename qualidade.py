from pathlib import Path
from PIL import Image
def quality(p):
    im=Image.open(p).convert('RGB')
    colors=im.getcolors(100000)
    red=sum(n for n,(r,g,b) in colors if r>220 and b<55 and g<160)
    black=sum(n for n,(r,g,b) in colors if max(r,g,b)<25)
    return int(len(colors)*60-red-black*.2)
run=next(Path('build').glob('campanha-*/'))
for p in sorted(run.glob('frame*.png')):
 print(int(p.stem[6:])//1000,quality(p),end=' | ')
