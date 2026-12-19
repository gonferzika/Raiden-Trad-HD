"""Localiza alterações nos mapas visíveis da fase 5 durante ambos os percursos."""
import numpy as np, json
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
seen={}
changes=Counter()
for rota in ('base','base-alt'):
    for n in range(47150,61000,50):
        def data(ext):return (root/rota/f'f{n}.{ext}').read_bytes()
        w=data('wram.bin')
        if w[0x1c7f]!=4:break
        v=data('vram.bin')
        r=json.loads(data('regs.json'))
        for k,addr in enumerate([23,29]):
            raw=int.from_bytes(w[addr:addr+2],'little',signed=True)+256
            y=raw+(r['vscroll'][k]-raw+128)%256-128
            i=y+1792*k
            assert r['hscroll'][k]==r['hscroll'][0]
            sc=r['bgsc'][k]
            m=np.frombuffer(v,'<u2',count=2048,offset=(sc&252)*512).reshape(2,32,32).transpose(1,0,2).reshape(32,64)
            for line in range((i+23)//8,(i+208)//8):
                if not -2976<=line<-2336:continue
                row=m[(line-224*k)%32,:44]
                key=(k,line)
                prev=seen.setdefault(key,row)
                if not np.array_equal(prev,row):
                    changes[(k,line*8)]+=1
print('Linhas por camada',Counter(k for k,y in seen))
print('Linhas que mudaram',len(changes),changes.most_common(32))

