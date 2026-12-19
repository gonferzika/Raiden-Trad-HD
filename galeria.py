from pathlib import Path
import csv,json
d=Path('Graficos')
def rows(name):
 with (d/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=';'))
data={'cenas':rows('capturas'),'objetos':rows('objetos'),'blocos':rows('blocos')}
html="""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Raiden Trad • Acervo gráfico</title>
<style>
*{box-sizing:border-box}body{background:#0c1018;color:#f5f6ff;font:16px/1.55 system-ui;margin:0 auto;padding:4vw;max-width:1240px}
h1{font-size:clamp(28px,5vw,56px);letter-spacing:-.05em;margin:0}h2{margin:0 0 10px;font-size:21px}p,small{color:#acbdd1}a,b{color:#7de7cf}a{text-decoration:none}a:hover{text-decoration:underline}
nav,header{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:18px}
button,select{border:1px solid #405066;border-radius:7px;padding:10px 15px;font:inherit;color:inherit;background:#192331;cursor:pointer}
button.on,button:hover{background:#8be8d3;color:#101722}article{background:#141e2b;padding:18px;border-radius:12px;min-width:0}
img{display:block;width:100%;image-rendering:pixelated;background:repeating-conic-gradient(#273341 0 25%,#202a37 0 50%) 0/20px 20px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(420px,100%),1fr));gap:14px}
.wrap{max-height:64vh;overflow:auto}#atlas{cursor:crosshair;min-width:768px}
#detail{display:flex;align-items:center;gap:22px;margin:12px 0}#detail img{width:96px}
.compare{position:relative}.compare img+img{position:absolute;inset:0;clip-path:inset(0 0 0 50%)}input{width:100%;accent-color:#7de7cf}
</style>
<b>RAIDEN TRAD &nbsp; / &nbsp; SUPER NINTENDO</b><h1>Acervo gráfico</h1>
<p>8 fases e final &nbsp; · &nbsp; 108 capturas &nbsp; · &nbsp; 363 peças de sprite &nbsp; · &nbsp; 12.109 blocos com paleta</p>
<nav><button class="on">Cenários</button><button>Sprites</button><button>Blocos</button><button>Comparar HD</button></nav>
<section><header><select id="fase" aria-label="Fase"></select><select id="cena" aria-label="Quadro"></select><a id="meta">Mapa e paletas em JSON</a></header>
<div class="grid" id="maps"></div><p>Os mapas são as áreas carregadas na memória de vídeo. As partes transparentes aparecem sobre o xadrez. Os blocos podem se repetir nas bordas durante a rolagem.</p></section>
<section hidden><article><h2 id="title"></h2>Selecione uma peça para abrir o PNG original.<div id="detail"></div><div class="wrap"><img alt="Atlas" id="atlas"></div></article></section>
<section hidden><article><h2>Original à esquerda · Nave redesenhada à direita</h2><p>Arraste para comparar. <a href="../HD/arte/Comparar.html">Ver as três poses redesenhadas</a>.</p>
<div class="compare"><img src="../HD/original/frame_003000.png" alt="Original"><img id="after" src="../HD/arte/provas/frame_003000.png" alt="Teste HD"></div>
<input type="range" aria-label="Divisão da comparação" oninput="document.querySelector('#after').style.clipPath='inset(0 0 0 '+this.value+'%)'">
<div class="grid"><article><h2>Nave original · 32 × 32</h2><img src="naves/0e5d29dbab5efd0e.png"></article><article><h2>PNG externo · 128 × 128</h2><img src="../HD/pack/0e5d29dbab5efd0e.png"></article></div></article></section>
<p><a href="enderecos.csv">Endereços na ROM</a> &nbsp; · &nbsp; <a href="posicoes.csv">Posições dos sprites</a> &nbsp; · &nbsp; <a href="../HD/pack/lista.txt">Pacote ativo</a></p>
<script>
const data=DATA, $=id=>document.getElementById(id);
let kind;
function draw(){
 const tag=$('cena').value;
 $('meta').href='dados/'+tag+'.json';
 $('maps').innerHTML=['BG1','BG2','BG3','OBJ'].map((l,i)=>{
 let url=(i===3?'cenas/':'mapas/')+tag+'_'+l+'.png';
 return '<article><h2>'+['Terreno','Detalhes','Texto e painel','Sprites em tela'][i]+' · '+l+'</h2><a href="'+url+'"><img src="'+url+'" alt="'+l+'"></a></article>'
 }).join('');
}
function populate(){
 $('cena').replaceChildren(...data.cenas.filter(c=>c.fase===$('fase').value).map(c=>new Option('Quadro '+(+c.quadro).toLocaleString('pt-BR'),c.cena)));
 draw();
}
for(let i=1;i<=9;i++)$('fase').add(new Option(i===9?'Final':'Fase '+i,i));
$('fase').onchange=populate;$('cena').onchange=draw;populate();
function selectPart(i){
 let a=data[kind][i];if(!a)return;
 let url=kind+'/'+a.id+'.png';
 $('detail').innerHTML='<img src="'+url+'"><div><a href="'+url+'">'+a.id+'.png</a><br>'+a.tamanho+' × '+a.tamanho+' px</div>';
}
$('atlas').onclick=e=>{
 const im=e.target,cols=kind==='objetos'?32:64;
 selectPart(Math.floor(e.offsetY*cols/im.clientWidth)*cols+Math.floor(e.offsetX*cols/im.clientWidth));
};
const buttons=[...document.querySelectorAll('nav button')];
buttons.forEach((btn,i)=>btn.onclick=()=>{
 buttons.forEach(b=>b.classList.toggle('on',b===btn));
 document.querySelectorAll('section').forEach((s,k)=>s.hidden=k!==[0,1,1,2][i]);
 if(i===1||i===2){
 kind=i===1?'objetos':'blocos';$('title').textContent=btn.textContent;
 $('atlas').src=kind+'.png';$('atlas').parentElement.scrollTop=0;selectPart(0);
 }
});
</script></html>"""
(d/'Galeria.html').write_text(html.replace('DATA',json.dumps(data,separators=(',',':'))),encoding='utf8')
