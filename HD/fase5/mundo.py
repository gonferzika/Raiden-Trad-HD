"""Decodifica faixas sobrepostas da fase 5 usando as coordenadas das duas camadas."""
from camera import camera, layers, root, np, Image
out=root/'mundo'
out.mkdir(exist_ok=True)
mapa=np.zeros((5136,352,4),'u1')
best=np.zeros(len(mapa),int)
for frame in range(47150,60951,50):
    s,run,y,z,r=camera(frame)
    if s>5 and y < -24032:
        break
    (_,a),(_,b),_=layers(frame)
    assert z-y==-1792 and r['hscroll'][0]==r['hscroll'][1],frame
    for h in range(8,216):
        line=23808+y+h
        score=min(h,224-h)
        if not 0<=line<len(mapa) or best[line]>=score:
            continue
        best[line]=score
        row=mapa[line]
        row[:]=a[(y+h)%256,:352]
        top=b[(z+h)%256,:352]
        mask=top[:,3]!=0
        row[mask]=top[mask]
        row[:,3]=255
assert best.all(),np.where(best==0)
for i in range(10):
    bottom=5120-512*i
    Image.fromarray(mapa[max(0,bottom-528):bottom+16]).save(out/f'base5_{i+1}.png')

