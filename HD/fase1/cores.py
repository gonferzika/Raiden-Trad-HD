from auditar import *
import numpy as np
D={}
for o in frames():
 if o.hd or o.t>142:continue
 D.setdefault((o.t,o.key),o)
for (t,k),o in D.items():
 px=render(o.raw,o.col,o.size);y,x=np.nonzero(px[:,:,3])
 colors=Counter(map(tuple,px[y,x,:3].tolist()))
 print(t,k[:4],x.min(),x.max(),y.min(),y.max(),colors.most_common(2))
