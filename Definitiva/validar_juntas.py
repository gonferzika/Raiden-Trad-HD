from PIL import Image
import numpy as np,re,collections
from pathlib import Path
hdr=Path('snesrecomp/runner/src/desktop/raiden_rails.h')
refs=[tuple(map(int,r)) for r in re.findall(r'{(\d+),(\d+),(\d+)}',hdr.read_text())]
a=np.asarray(Image.open('Definitiva/pack/estrutura7.png').convert('RGBA'))
tiles=a.reshape(272,16,22,16,4).transpose(0,2,1,3,4)
key={tiles[y//16,x//16].tobytes():k for k,x,y in refs}
grid=np.array([[key.get(t.tobytes(),-1 if t[:,:,3].max()==0 else -2) for t in row] for row in tiles])
# One straight tile doubles as the right hand junction opposite the left T.
assert grid[116,20]==0 and grid[116,19]==3
e=np.fromfile('Definitiva/juntas7.dat','<u4').reshape(272,22,64,4).transpose(0,1,3,2)
grid[1856//16,320//16]=21
ports={0:'UD',3:'LR',5:'UD',8:'LR',13:'LR',20:'UDR',21:'UDL',68:'UDLR',69:'ULR',70:'DLR'}
for kind in range(14,18):
 t=tiles[grid==kind][0,:,:,3]
 ports[kind]=''.join(c for c,line in zip('UDLR',(t[0],t[-1],t[:,0],t[:,-1])) if line.all())
assert len(set(ports[k] for k in range(14,18)))==4
checked=collections.Counter()
for y,x in np.argwhere(np.isin(grid,list(ports))):
 k=int(grid[y,x])
 expected=ports[k]
 edge=e[y,x]
 cover=(edge!=0).sum(1)
 contrast=((edge[:,8:-8]>>8)&255).std(1)
 if 14<=k<=17 or k==13:active=cover>=48
 elif k in (5,8):active=contrast<1
 else:active=contrast>30
 observed=''.join(c for c,ok in zip('UDLR',active) if ok)
 assert observed==expected,(x,y,k,observed,expected)
 if k==13:
  for line in edge[2:]:assert list(np.flatnonzero(np.diff(line!=0)))==[3,27,35,59]
 for c,dy,dx,back in [('U',-1,0,'D'),('D',1,0,'U'),('L',0,-1,'R'),('R',0,1,'L')]:
  if c not in expected:continue
  y1,x1=y+dy,x+dx
  assert 0<=x1<22 and 0<=y1<272
  neighbor=int(grid[y1,x1])
  assert neighbor!=-1,(k,x,y,c)
  if neighbor in ports and k!=13:assert back in ports[neighbor],(k,x,y,c,neighbor)
  elif neighbor==-2:
   t=tiles[y1,x1,:,:,3]
   assert {'U':t[0],'D':t[-1],'L':t[:,0],'R':t[:,-1]}[back].any(),(x,y,c)
 checked[k]+=1
print(sum(checked.values()),checked)
assert sum(checked.values())==736
assert len(refs)==len(key)==29
for y,x in np.argwhere(grid==11):
 assert grid[y,x+1]==12
 assert (e[y,x:x+2]!=0).all()
 for i,dx in ((x,-1),(x+1,1)):
  neighbor=grid[y,i+dx]
  if neighbor in ports:assert ('R' if dx==-1 else 'L') in ports[neighbor]
assert (grid==11).sum()==(grid==12).sum()==38
for edge in e[grid==6]:
 assert (edge[:2]!=0).sum(1).tolist()==[44,44] and not edge[2:].any()
 assert np.array_equal(edge[0]!=0,edge[1]!=0)
for kind in (22,24,32,34,48):
 for y,x in np.argwhere(grid==kind):assert grid[y,x+1]==kind+1
 assert (grid==kind).sum()==(grid==kind+1).sum()
# The original side sockets at y=1840..1887 replace the outer half
# of each beam for three rows. Verify both sides of those sockets.
for kind,dx,col in [(1,1,12),(2,-1,9)]:
 unmatched={(int(y),int(x)) for y,x in np.argwhere(grid==kind) if grid[y,x+dx]!=kind+dx}
 assert unmatched=={(y,col) for y in range(115,118)}
 for y,x in unmatched:
  assert (grid[y,[x+dx,x+2*dx]]==-2).all()
  assert tiles[y,x+dx,:,:,3].any()
 assert grid[116,col+3*dx]==8
print('Support pairs, twin rails and matching plates OK')
