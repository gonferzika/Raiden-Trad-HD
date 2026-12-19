from pathlib import Path
import csv
p=Path('HD/fase1')
active={l.split()[1] for l in Path('HD/pack/lista.txt').read_text().splitlines()}
with (p/'inventario.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f,delimiter=';')
 w.writerow(['camada','id','primeira_amostra','no_pacote_inicial'])
 for name in ['enderecos','posicoes']:
  seen={}
  with open('Graficos/'+name+'.csv',encoding='utf-8-sig') as src:
   for r in csv.DictReader(src,delimiter=';'):
    if r['cena'].startswith('F01_'):seen.setdefault((r.get('camada','OBJ'),r['id']),r['cena'])
  for (layer,k),scene in seen.items():w.writerow([layer,k,scene,int(k in active)])
  keys={k for layer,k in seen}
  print(name,len(keys),len(keys&active))
lines=['wait 2250','forcepoke 1c57 03','wait 48','dump f2300']
for i in range(2350,11001,50):lines.extend(['wait 50','dump f'+str(i)])
(p/'percurso.txt').write_text('\n'.join(lines)+'\n')
