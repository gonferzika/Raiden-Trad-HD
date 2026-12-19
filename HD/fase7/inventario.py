from pathlib import Path
import struct, sys, csv
from PIL import Image
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'Auditoria'))
from painel import Sessao,sprite
def catalogo():
    known={(t,r):id for name in ['unidades.bin','unidades2.bin','unidades3.bin','unidades4.bin','unidades5.bin','unidades6.bin'] for t,id,r in struct.iter_unpack('<HH128s',(here.parent/'pack'/name).read_bytes())}
    novos={}
    for fonte in ('base','base-alt'):
        for path in (here/fonte).glob('Auditoria/*/eventos.csv'):
            s=Sessao(path.parent)
            s.atualizar()
            for r in s.itens.values():
                key=(r['tile'],r['planos'])
                if r['fase']==7 and key not in known:
                    novos.setdefault(key,dict(r,fonte=fonte))
    return list(novos.values())
if __name__=='__main__':
    parts=catalogo()
    ids={(t,r):i for t,i,r in struct.iter_unpack('<HH128s',(here.parent/'pack/unidades7.bin').read_bytes())}
    assert set(ids)=={(r['tile'],r['planos']) for r in parts}
    print(len(parts))
    if not parts:sys.exit()
    folha=Image.new('RGBA',(16*18,18*((len(parts)+15)//16)),(60,60,80,255))
    with (here/'inventario.csv').open('w',newline='') as f:
        writer=csv.writer(f,delimiter=';')
        campos=['fonte','tile','primeiro','ultimo','x','y','atributo','tamanho','slot']
        writer.writerow(['indice','id_hd','arte']+campos)
        for i,r in enumerate(parts):
            folha.alpha_composite(sprite(r),(18*(i%16),18*(i//16)))
            key=ids[r['tile'],r['planos']]
            nome=('trilho H' if key<716 else 'trilho V' if key<732 else 'cruzador' if key<739 else 'propulsor' if key<742 else 'reator' if key<747 else 'grade' if key==747 else 'tampa')
            writer.writerow([i,key,nome]+[r[k] for k in campos])
    folha.save(here/'pecas.png')


