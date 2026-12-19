from pathlib import Path
import json, hashlib, wave, sys
from collections import defaultdict

root=Path(__file__).resolve().parent
b=root/'build'
run=b/sys.argv[1] if len(sys.argv)>1 else max(p for p in b.glob('campanha-*') if p.is_dir())
def pct(log):
    for line in log.read_text().splitlines():
        if line.startswith('{"snesrecomp_processor":{"processor":"S-CPU"'):
            return json.loads(line)['snesrecomp_processor']['native_percent']
def sha(file):return hashlib.sha256(file.read_bytes()).hexdigest()
def pt(n):return f'{n:,.0f}'.replace(',','.')
def dec(n):return f'{n:.2f}'.replace('.',',')
sets=['referencia2','perfil','candidato']
hashes=[{p.name:sha(p) for p in (b/s).glob('*.png')} for s in sets]
if not (len(hashes[0])==67 and hashes[0]==hashes[1]==hashes[2]): raise ValueError('Capturas divergentes')
audio=[sha(b/(s+'.wav')) for s in sets]
if len(set(audio))!=1: raise ValueError('WAV divergente')
with wave.open(str(b/'candidato.wav')) as w:
    seconds=w.getnframes()/w.getframerate()
log=run.with_suffix('.log')
cpu=pct(log)
frames=defaultdict(list)
for f in run.glob('etapa*.wram.bin'):
    frame=int(f.name[5:-9])*1000
    data=f.read_bytes()
    if len(data)!=131072:continue
    index=data[0x1c7f]
    png=run/f'frame_{frame+1:06}.png'
    if index<8 and png.exists():frames[index+1].append(frame+1)
for v in frames.values(): v.sort()
rows=''
for label,name in [('Versão inicial','perfil'),('Com perfil da fase 1','candidato')]:
    n=pct(b/(name+'.log'))
    rows+=f'<div class="label">{label}<strong>{dec(n)}%</strong></div><div class="bar"><div style="width:{n}%"></div></div>'
from PIL import Image
from estados import verificar
verificar()
def quality(p):
    im=Image.open(p).convert('RGB')
    colors=im.getcolors(100000)
    red=sum(n for n,(r,g,b) in colors if r>220 and b<55 and g<160)
    black=sum(n for n,(r,g,b) in colors if max(r,g,b)<25)
    return int(len(colors)*60-red-black*.2)
cards=''
for n,nums in sorted(frames.items()):
    mid=max(nums,key=lambda i:quality(run/f'frame_{i:06}.png'))
    def path(i):return f'build/{run.name}/frame_{i:06}.png'
    links=' '.join(f'<a href="{path(i)}">{pt(i)}</a>' for i in nums)
    cards+=f'<article><a href="{path(mid)}"><img src="{path(mid)}" alt="Captura da fase {n}"></a><h3>Fase {n} <small>{pt(nums[0])} – {pt(nums[-1])}</small></h3><details><summary>Ver {len(nums)} capturas</summary>{links}</details></article>'
ending=''
if run.name=='campanha-20261216-210224' and cpu is not None:
    ending=f'<h2>Final alcançado</h2><p>A partida assistida completou as oito fases e chegou à mensagem final. A execução terminou no limite programado de 110.001 quadros. O teste completo não foi comparado ao interpretador.</p><div class="grid"><img src="build/{run.name}/frame_109001.png" alt="Mensagem final"><img src="build/{run.name}/frame_110001.png" alt="Continuação da mensagem"></div>'
status='Teste em andamento' if cpu is None else f'{dec(cpu)}% de ciclos nativos no teste prolongado'
page=f'''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Raiden Trad | Testes de recompilação</title>
<style>
body{{margin:auto;padding:5vw;max-width:990px;background:#101720;color:#eff4ff;font:16px/1.55 system-ui}}
h1{{font-size:clamp(32px,5vw,64px);letter-spacing:-.05em;margin:0}}h2{{margin:42px 0 12px}}
small,p{{color:#b8c7da}}small{{font-size:13px;font-weight:400}}b,a,summary{{color:#6ce2cc}}summary{{cursor:pointer}}
.label,h3{{display:flex;align-items:center;justify-content:space-between;margin:10px 0}}
.bar{{background:#344253;border-radius:5px;overflow:hidden;margin-bottom:18px}}.bar div{{background:#6ce2cc;height:12px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,285px),1fr));gap:18px}}
article{{background:#192430;padding:14px;border-radius:10px}}img{{width:100%;display:block;image-rendering:pixelated}}details a{{margin-right:8px}}
</style><b>SNES &nbsp; / &nbsp; WINDOWS x64</b><h1>Raiden Trad</h1>
<p>ROM americana · CRC32 02CE6C96 · SNESRecomp 35aee45</p>
<h2>Execução nativa da CPU principal</h2>{rows}
<p>O percurso de 6.601 quadros usa os mesmos comandos nas duas versões. As barras medem a parcela de ciclos simulados da CPU executada em código nativo. O restante passou pelo interpretador. Esses percentuais não medem velocidade nem cobertura de toda a ROM.</p>
<div class="grid"><article><b>67 de 67 imagens idênticas</b><br>Uma captura a cada 100 quadros, em 320 × 240.</article>
<article><b>{dec(seconds)} segundos de áudio idêntico</b><br>WAV estéreo de 48 kHz, comparado integralmente por SHA-256.</article></div>
<p>A referência usa o interpretador do mesmo motor. A comparação detecta regressões entre versões, sem atestar fidelidade ao console físico. <a href="build/candidato.log">Log</a> · <a href="build/candidato.wav">Ouvir captura</a></p>
<h2>Comparação até a terceira fase</h2>
<p>Em 32.001 quadros com vidas fixas, a versão recompilada executou {dec(pct(b/'voo.log'))}% dos ciclos nativamente. As 33 imagens coincidiram com a referência. Em 30 pontos, as quatro áreas verificadas foram idênticas byte a byte, incluindo RAM principal, memória de vídeo, atributos de sprites e paletas. <a href="build/voo.log">Execução recompilada</a> · <a href="build/ref32.log">Referência</a></p>
<h2>Campanha assistida · {len(frames)} de 8 fases observadas</h2>
<p>{status}. O roteiro de testes mantém três vidas na RAM a partir do quadro 2.250. A cada mil quadros, lê o contador em WRAM $1C7F e captura a imagem seguinte. Os números indicam quadros amostrados. Uma entrada em uma fase não confirma que ela foi concluída.</p>
<div class="grid">{cards}</div>{ending}
<p><a href="build/{run.name}.log">Log da campanha</a> · <a href="Arcade/preview/frame_002501.png">Prévia do filtro CRT</a></p></html>'''
(root/'Relatorio.html').write_text(page,encoding='utf8')
print(status,dict((n,(min(v),max(v))) for n,v in frames.items()))
