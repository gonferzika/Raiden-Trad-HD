from pathlib import Path
from statistics import median
import re
D=Path(__file__).parent
data={n:[[],[]] for n in range(1,9)}
for group in ('1','5','Extra'):
 s=(D/f'Desempenho{group}/teste.log').read_text(errors='replace')
 a=[tuple(map(int,t)) for t in re.findall(r'^BENCH (\d+) ([01]) (\d+) (\d+)$',s,re.M)]
 # Repeat the final slot of each batch and the stage 5 scene without an active wave.
 for j in range(3 if group=='Extra' else 11):
  if group=='5' and j==1:continue
  n=[4,5,8][j] if group=='Extra' else int(group)+j//3
  rows=[(wave,ns/1e6) for f,wave,ns,_ in a if 8<f-318*j<318 and abs(f-318*j-200)>2 and ns>0]
  assert len(rows)>275 and sum(w for w,t in rows)>0,(group,j,len(rows))
  for wave,t in rows:data[n][wave].append(t)
out=['# Desempenho do Remaster em 1600 × 900','',
'Três cenas por fase com o monitor lateral ativo, sem sincronização vertical. Tempos entre quadros em milissegundos. A onda é considerada ativa quando ocupa mais de 128 pixels. Foram excluídos o início de cada carregamento, a captura PNG e dois quadros de cada lado dela, além de registros incompletos.','',
'P95 indica o tempo dentro do qual 95% dos quadros foram processados. A 60 FPS, cada quadro dispõe de 16,67 ms. As amostras não medem o monitor físico nem cobrem a fase inteira.','',
'| Fase | P95 sem onda | Mediana com onda | P95 com onda | Acima de 16,67 ms sem onda | Acima de 16,67 ms com onda |',
'|---|---:|---:|---:|---:|---:|']
def p95(a):return sorted(a)[int(.95*len(a))]
def slow(a):return f'{sum(t>1000/60 for t in a)}/{len(a)}'
for n,(base,wave) in data.items():
 out.append(f'| {n} | {p95(base):.2f} | {median(wave):.2f} | {p95(wave):.2f} | {slow(base)} | {slow(wave)} |'.replace('.',','))
print('\n'.join(out[-8:]))
(D/'Desempenho.md').write_text('\n'.join(out)+'\n',encoding='utf8')
