from inventario import *
import mmap
def eventos(fonte='base'):
    indices={(r['tile'],r['planos']):i for i,r in enumerate(catalogo())}
    with (here/fonte/'auditoria.bin').open('rb') as arq:
        with mmap.mmap(arq.fileno(),0,access=mmap.ACCESS_READ) as data:
            for q,slot,a,xy,n,h,f,pal,raw in struct.iter_unpack('<I6H32s128s',data):
                if f!=6 or h:continue
                k=indices.get((a&511,raw))
                if k is not None:
                    y=xy>>8
                    yield q,k,slot,xy&255,y if y<224 else y-256,a,pal,raw
if __name__=='__main__':
    frames=set(map(int,sys.argv[1:]))
    for q,i,s,x,y,a,pal,raw in eventos():
        if q in frames:print(f'{q} {i} {s} {x} {y} {a>>14}')


