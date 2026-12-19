from auditar import *
by=defaultdict(list)
for o in frames():
 if o.f in [2460,3300,4250,4620,5200,5750,6000,7500,7800,8400] and not o.hd: by[o.f].append(o)
for n,L in by.items():
 print(n,' '.join('%d:%d/%d,%d'%(o.t,o.flip,o.x,o.y) for o in sorted(L,key=lambda o:o.slot) if o.t not in (134,142,102) and (n<7000 or o.t>=256 or o.t==160))[:330])
