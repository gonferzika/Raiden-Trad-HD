"""Renderiza referências OBJ a partir da paleta e dos planos da ROM."""
from inventario import *
parts=catalogo()
assert len(parts)==46
with (here.parent/'pack/unidades5.bin').open('wb') as f:
    for i,r in enumerate(parts):
        f.write(struct.pack('<HH128s',r['tile'],500+i,r['planos']))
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
boss=montar([[44,None,None,(44,1)],[41,43,(43,1),(41,1)],[38,34,(34,1),(38,1)],
             [29,33,26,32],[20,22,15,16],[13,18,(18,1),(13,1)],[14,None,None,(14,1)]])
boss.save(here/'casco.png')
sheet=Image.new('RGBA',(192,192))
def montar_pos(pos):
    for x,y,i,fx in pos:
        sheet.alpha_composite(sprite(dict(parts[i],atributo=fx<<14)),(x,y))
montar_pos([(8,32,9,0),(72,32,9,1),(8,48,8,0),(72,48,8,1)])
sheet.alpha_composite(montar([[11,12,(11,1)],[5,10,(5,1)],[7,6,(7,1)]]),(24,24))
sheet.alpha_composite(montar([[3,4],[2,0]]),(128,32))
sheet.alpha_composite(montar([[37,42,45,36],[31,23,30,24]]),(16,128))
sheet.alpha_composite(montar([[35,(35,1)],[40,(40,1)],[17,(17,1)]]),(128,120))
sheet.save(here/'aeronaves.png')
folha('detalhes',[[[1]],[[27]],[[39]],[[28,(28,1)]]])
