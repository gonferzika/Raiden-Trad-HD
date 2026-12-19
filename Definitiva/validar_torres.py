from pathlib import Path
import struct, subprocess,tempfile
root=Path(__file__).resolve().parents[1]
src=(root/'snesrecomp/runner/src/desktop/raiden_units.h').read_text()
code=src.split('}else if(id<=78){',1)[1].split('}else if(id<=91',1)[0]
test="""
#include <stdio.h>
int main(void){
 int t,flip,u,v;
 while(scanf("%d%d%d%d",&t,&flip,&u,&v)==4){
 int k,w,h,rot=0,fx=flip&1,fy=flip>>1,TURRET=7;
 """+code+r"""
 printf("%d %d %d\n",u&255,v&255,rot);
 }
}
"""
parts={}
for f,s,b,xy,sz,*_ in struct.iter_unpack('<I6H32s128s',(root/'HD/fase1/antes.bin').read_bytes()):
 t=b&511
 if t in (324,326,328,330,332,334) and (b>>9&7)>=5:
  parts[f,s]=(t,b>>14,xy%256,xy//256)
with tempfile.TemporaryDirectory(dir=root/'Definitiva') as d:
 exe=Path(d)/'check.exe'
 subprocess.run([root/'kits/w64devkit/bin/gcc.exe','-x','c','-','-o',exe],input=test,text=True,check=True)
 rows=subprocess.check_output([exe],input=''.join('%d %d %d %d\n'%p for p in parts.values()),text=True).splitlines()
 anchors=dict(zip(parts,rows,strict=True))
 pairs=0
 for (f,s),(t,flip,x,y) in parts.items():
  if t%4==2 and parts.get((f,s-1),(-1,))[0]==t-2:
   assert anchors[f,s]==anchors[f,s-1],(f,s)
   pairs+=1
 assert pairs==879
 assert anchors[5800,11]!=anchors[5800,17]
 print(pairs,'pairs OK')


