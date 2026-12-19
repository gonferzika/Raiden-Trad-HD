from auditar import *
by=defaultdict(list)
for o in frames():
 if o.t in (128,134,328,330,332,334,324,326,236,142,428,430,396,160,162,164,168,352,356,360) and o.pal!=7:by[o.t,o.pal,o.flip].append((o.f,o.x,o.y,o.slot))
for k,v in sorted(by.items()):print(k,v[len(v)//2])
