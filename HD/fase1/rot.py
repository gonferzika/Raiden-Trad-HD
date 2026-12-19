from auditar import *
flags={}
layout=set()
for o in frames():
 if o.hd!=0:continue
 if o.t in (134,160,164,168,196,200,202,236,224,324,328,330,326,332,334,352,356,360,364,70,72,74,76,128,64,102):layout.add((o.t,o.pal,o.flip))
 flags.setdefault((o.t,o.key,o.pal),o)
print({t:''.join(str(f) for f in range(4)if any(a==t and c==f for a,b,c in layout)) for t in sorted(set(a for a,b,c in layout))})
for i,r in enumerate(csv.DictReader(open(root/'pendentes.csv'))):
 if i in (0,1,2,6,8,15,16,17,18,19,20,22,33,34,35,45,47,51,65,73,74,75,76,77,78,90,96,104):
  o=flags[(int(r['tile']),r['key'],int(r['pal']))]
  mask=render(o.raw,o.col,16)[:,:,3]>0
  print(i,o.t,' '.join(''.join(' .o*#'[int(j)] for j in row) for row in mask.reshape(8,2,8,2).sum((1,3))))
