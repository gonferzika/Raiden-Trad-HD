from auditar import *
d=defaultdict(Counter)
for o in frames():
 if o.stage==0:d[(o.t,o.pal)][o.hd]+=1
print('mixed',[(k,v) for k,v in d.items() if len(v)>1]);print('covered',sorted(k for k,v in d.items() if 1 in v))
