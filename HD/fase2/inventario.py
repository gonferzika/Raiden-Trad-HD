from pathlib import Path
import csv
p=Path(__file__).resolve().parent
g=p.parents[1]/'Graficos'
active={l.split()[1] for l in (p.parent/'pack/lista.txt').read_text().splitlines()}
with (p/'inventario.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f,delimiter=';')
 w.writerow(['camada','id','amostra','tambem_fase1','lista_png'])
 for name in ['enderecos','posicoes']:
  seen={};old=set()
  for r in csv.DictReader((g/(name+'.csv')).open(encoding='utf-8-sig'),delimiter=';'):
   key=r['id']
   if r['cena'].startswith('F01_'):old.add(key)
   if r['cena'].startswith('F02_'):seen.setdefault((r.get('camada','OBJ'),key),r['cena'])
  for (layer,k),scene in seen.items():w.writerow([layer,k,scene,int(k in old),int(k in active)])
  keys={k for layer,k in seen}
  print(name,len(keys),'shared',len(keys&old))
lines=['wait 2250','forcepoke 1c57 03','wait 7948','dump f10200']
for i in range(10250,25001,50):lines.extend(['wait 50','dump f'+str(i)])
(p/'percurso.txt').write_text('\n'.join(lines)+'\n')
