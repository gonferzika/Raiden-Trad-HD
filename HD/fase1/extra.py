from auditar import *
miss=defaultdict(list);allslots=Counter()
for o in frames():
 if o.stage:continue
 allslots[o.hd]+=1
 if o.hd==0:miss[(o.t,o.key,o.pal)].append(o.f)
print(allslots,len(miss))
for k,v in sorted(miss.items()):print(k,min(v),max(v),len(v))
