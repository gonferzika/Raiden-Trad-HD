from pathlib import Path
from PIL import Image
import numpy as np, hashlib
base=Path('HD/arte')
ids=['0e5d29dbab5efd0e','a83dfbd92170c016','518db1ae6a779f9e']
cards=''
for name,k in zip(['Inclinação A','Voo reto','Inclinação B'],ids):
 p=Path('HD/pack')/(k+'.png')
 assert p.read_bytes()==(base/p.name).read_bytes()
 with Image.open(p) as a,Image.open('Graficos/naves/'+p.name) as mask:
  assert a.size==(128,128) and a.mode=='RGBA'
  assert np.array_equal(np.asarray(a)[:,:,3],np.asarray(mask)[:,:,3].repeat(4,0).repeat(4,1))
 cards+=f'<article><h2>{name}</h2><div class="duo"><img src="anterior/{p.name}" alt="Anterior"><a href="{p.name}"><img src="{p.name}" alt="Redesenho"></a></div></article>'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(base/'provas/partida.wav')==sha(Path('HD/teste2.wav'))
for f in (base/'provas').glob('*.png'):
 with Image.open(f) as a,Image.open(Path('HD/teste2')/f.name) as b:
  delta=np.any(np.asarray(a)!=np.asarray(b),axis=2)
  if delta.any():
   y,x=np.where(delta)
   print(f.name,x.max()-x.min()+1,y.max()-y.min()+1)
   assert np.ptp(x)<160 and np.ptp(y)<144
html="""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Raiden Trad · Nave 01</title>
<style>
body{max-width:1152px;margin:auto;padding:4vw;background:#0c121e;color:#f8fcff;font:16px/1.5 system-ui}b,a{color:#73e5d0}h1{letter-spacing:-.05em;font-size:clamp(32px,5vw,62px);margin:8px 0}p{color:#c3d0e1}h2{font-size:18px;margin:0 0 12px}
section,.duo{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr));gap:12px}
.duo{grid-template-columns:1fr 1fr}article{background:#192437;border-radius:14px;padding:16px}img{width:100%;display:block;image-rendering:pixelated}
input{width:100%;accent-color:#73e5d0}figure{margin:15px 0;position:relative}figure img+img{position:absolute;inset:0;clip-path:inset(0 0 0 40%)}
</style><b>RAIDEN TRAD &nbsp; / &nbsp; ARTE HD</b><h1>Nave do jogador</h1>
<p>Em cada par, o sprite anterior fica à esquerda e o redesenho à direita. Clique na nova arte para abrir o PNG de 128 × 128 pixels.</p>
<section>CARDS</section>
<h2 style="margin-top:32px">Primeira fase · quadro 3.000</h2><p>Arraste a divisória sobre a nave para comparar a mesma partida.</p>
<input type="range" aria-label="Divisória" value="40" oninput="document.getElementById('nova').style.clipPath='inset(0 0 0 '+this.value+'%)'">
<figure><img src="../teste2/frame_003000.png" alt="Antes"><img id="nova" src="provas/frame_003000.png" alt="Depois"></figure>
<a href="../Validacao.html">Testes de paleta e oclusão</a> · <a href="frente.png">Arte frontal</a> · <a href="inclinada.png">Arte em curva</a></html>"""
(base/'Comparar.html').write_text(html.replace('CARDS',cards),encoding='utf8')
