from auditar import *
scenes={2450,3300,4140,4530,4650,5750,5990,7490,7850}
g=defaultdict(list)
for o in frames():
 if o.f in scenes and o.pal>=4 and o.pal!=6:g[o.f].append(o)
for k,L in g.items():
 print(k,' '.join('%d=%d/%d,%d/%d'%(o.slot,o.t,o.x,o.y,o.flip) for o in sorted(L,key=lambda o:o.slot) if o.slot<=55))
def sprite(n,lo,hi,name):
 L=sorted([o for o in g[n] if lo<=o.slot<=hi],key=lambda o:-o.slot)
 Y=lambda o:o.y if o.y<=224 else o.y-256
 x0=min(o.x for o in L);y0=min(map(Y,L))
 img=np.zeros((max(Y(o)+16 for o in L)-y0,max(o.x+16 for o in L)-x0,4),'u1')
 for o in L:
  b=render(o.raw,o.col,o.size)[::(-1 if o.flip&2 else 1),::(-1 if o.flip&1 else 1)]
  j,i=np.nonzero(b[:,:,3]);img[Y(o)+j-y0,o.x+i-x0]=b[j,i]
 Image.fromarray(img).save(out/(name+'.png'))
for args in [(2450,8,11,'caca'),(3300,8,18,'bombardeiro'),(4140,6,13,'transporte'),(4530,11,26,'forte'),(4650,5,8,'cacah'),(4650,13,16,'cacadiag'),(5750,16,21,'tanque'),(5990,14,19,'asa'),(7850,3,6,'torrediag')]:sprite(*args)
