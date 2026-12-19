"""Reuses the target's compile flags and linked objects, replacing only main."""
from pathlib import Path
import subprocess,os
root=Path(__file__).resolve().parent
os.chdir(root/'build')
os.environ['PATH']=str(root/'kits/w64devkit/bin')+os.pathsep+os.environ['PATH']
ninja=str(root/'kits/py/bin/ninja.exe')
rsp=Path('CMakeFiles/RaidenTradSNESRecomp.rsp')
if not rsp.exists():
 (root/'RaidenTradSNESRecomp/src/main.c').touch()
subprocess.run([ninja,'-d','keeprsp','RaidenTradSNESRecomp'],check=True)
cmd=next(l for l in subprocess.check_output([ninja,'-t','commands','RaidenTradSNESRecomp'],text=True).splitlines() if '/src/main.c.obj -c ' in l)
cmd=cmd.split(' -MD -MT ')[0]+' -o rdtest.obj -c ../rdtest.c'
subprocess.run(cmd,check=True)
original='CMakeFiles/RaidenTradSNESRecomp.dir/src/main.c.obj'
text=rsp.read_text()
assert text.count(original)==1
Path('rdtest.rsp').write_text(text.replace(original,'rdtest.obj'))
subprocess.run(['c++.exe','-static','@rdtest.rsp','-o','../HD/rdtest.exe'],check=True)
os.chdir(root/'HD')
subprocess.run(['./rdtest.exe'],env=dict(os.environ,RAIDEN_HD='1'),check=True)
