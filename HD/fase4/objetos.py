"""Renderiza referências OBJ a partir da paleta e dos planos da ROM."""
from inventario import *
parts=catalogo()
assert len(parts)==100
with (here.parent/'pack/unidades4.bin').open('wb') as f:
    for i,r in enumerate(parts):
        f.write(struct.pack('<HH128s',r['tile'],400+i,r['planos']))
def montar(linhas):
    im=Image.new('RGBA',(16*len(linhas[0]),16*len(linhas)))
    for y,row in enumerate(linhas):
        for x,index in enumerate(row):
            if index is None:continue
            i,flip=index if type(index)==tuple else (index,0)
            im.alpha_composite(sprite(dict(parts[i],atributo=flip<<14)),(x*16,y*16))
    return im
def folha(nome,quadros):
    sheet=Image.new('RGBA',(160,160))
    for j,rows in enumerate(quadros):
        obj=montar(rows)
        sheet.alpha_composite(obj,(80*(j%2)+(80-obj.width)//2,80*(j//2)+(80-obj.height)//2))
    sheet.save(here/(nome+'.png'))
folha('defesas',[
 [[2,3,(2,1)],[4,5,(4,1)],[0,1,(0,1)]],
 [[17,16,15,10],[14,11,13,12],[9,7,8,6]],
 [[38,39,(38,1)],[37,36,(37,1)],[35,34,(35,1)]],
 [[None,45,(45,1),None],[40,42,43,(40,1)],[None,41,(41,1),None]]])
folha('motores',[
 [[(54,1),(55,1),55,54],[(50,1),(52,1),52,50],[(47,1),(48,1),48,47],[(46,1),(49,1),49,46]],
 [[93,88,95,94],[85,91,83,86],[(93,2),(88,2),(95,2),(94,2)]],
 [[97,98],[92,84]],[[82,80,81],[60,70,78],[75,74,65]]])
folha('asas',[
 [[68,62],[(68,2),(62,2)]],[[69,66,76],[63,73,61]],[[71,79,64],[58,67,72]],[[77,59],[(77,2),(59,2)]]])
folha('cacas',[[[25,(25,1)],[18,(18,1)]],[[24],[21]],[[27,28],[20,29]],[[23,(23,1)],[26,(26,1)]]])
folha('extras',[[[57]],[[32]],[[51]],[[89]]])
