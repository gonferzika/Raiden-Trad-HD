"""Checks the real PPU fixture and the gameplay benchmark. Run after compilar_teste.py and Medir-HD.ps1."""
from pathlib import Path
import numpy as np
from PIL import Image
import hashlib, json, re, statistics

base=Path(__file__).resolve().parent
hdroot=base/'HD'
d=hdroot/'testes'
def read(path):
    with Image.open(path) as im:return np.asarray(im.convert('RGB'))
def hd(tag):return read(d/(tag+'-hd.png'))
def native(tag):return read(d/(tag+'-snes.png')).repeat(4,0).repeat(4,1)
def ship(tag):return hd(tag)[400:528,400:524]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def same(name,a,b):
    if not np.array_equal(a,b):raise ValueError(name)
    print('OK',name)
a=ship('nave')
same('PNG externo',a,read(hdroot/'pack/0e5d29dbab5efd0e.png')[:,:124])
same('segunda pose',ship('animacao'),read(hdroot/'pack/518db1ae6a779f9e.png')[:,:124])
same('horizontal',a[:,::-1],ship('horizontal'))
same('vertical',a[::-1],ship('vertical'))
# With hand-painted colours the PPU keeps the offset from the nearest
# original SNES shade. Derive the expected value from the archived CGRAM.
pal=np.fromfile(base/'build/campanha-20261216-210224/etapa3.cgram.bin',dtype='<u2')[129:144]
rgb=(pal[:,None]>>np.array([0,5,10]))&31
rgb=rgb*8+rgb//4
nearest=rgb[((a[:,:,None,:]-rgb)**2).sum(3).argmin(2)]
swapped=np.clip(a+nearest[:,:,::-1]-nearest,0,255).astype('uint8')
assert np.any(swapped!=a)
same('paleta',swapped,ship('paleta'))
same('rolagem',hd('terreno')[8:,12:],hd('rolagem')[:-8,:-12])
same('borda',a[:,36:],hd('borda')[400:528,:88])
same('espelhamento do mapa',hd('mosaico')[::-1,::-1],hd('mosaico-hv'))
same('sem arte',hd('sem-pacote'),read(d/'sem-pacote-snes.png'))
assert hd('sem-pacote').any() and not hd('apagado').any()
for t in ['oclusao','prioridade']:
    c=native(t)
    mask=(c==[255,255,0]).all(2)
    assert 0<np.sum(mask & hd('nave').any(2))<hd('nave').any(2).sum()
    same(t,hd(t),np.where(mask[:,:,None],c,hd('nave')))
normal=hd('nave')
for i in range(49):
    tag=f'sequencia{i:02}'
    captured=hd(tag)
    expected=normal.copy()
    if i%2:expected[400:528,400:524]=swapped
    expected[420:484,4*(84+i):4*(100+i)]=[255,255,0]
    if not np.array_equal(expected,captured):raise ValueError(tag)
print('OK 49 frames, alternating palette and moving occlusion')
value=(a.astype('int32')>>3)
fade=(value*16+15)//30
same('brilho',ship('fade'),(fade<<3)|(fade>>2))
value[:,:,0]=np.minimum(31,value[:,:,0]+9)
mask=a.any(2)
same('soma fixa',ship('soma')[mask],((value<<3)|(value>>2))[mask])
for tag in ['nave','oclusao','prioridade','paleta','rolagem','borda','animacao','horizontal','vertical']:
    assert np.any(hd(tag)!=native(tag)),tag
logs=[(hdroot/f'teste{i}.log').read_text() for i in range(1,5)]
fps=[];cycles=[];wave=[];captures=[]
for i,log in enumerate(logs,1):
    execution=next(json.loads(s)['snesrecomp_execution'] for s in log.splitlines() if s.startswith('{"snesrecomp_execution"'))
    assert execution['frame']==3601 and execution['dispatch_misses']==0
    cycles.append(execution)
    fps.append(float(re.search(r'frame service:.* fps=([0-9.]+)',log)[1]))
    wave.append(sha(hdroot/f'teste{i}.wav'))
    captures.append({p.name:sha(p) for p in (hdroot/f'teste{i}').glob('*.png')})
    if i in [2,3]:
        assert len(re.findall(r'\[RD-PPU\] \w+ pixels=[1-9]',log))==11
assert all(c==cycles[0] for c in cycles) and len(set(wave))==1
assert len(captures[1])==len(captures[0])==27 and captures[0]==captures[3] and captures[1]==captures[2]
assert sha(base/'rom/raiden.sfc')=='5fd7666e509f9d3cf1fd6b209dc22f2f3848f74eae7b83239d1090e031fc6df2'
assert sha(base/'Arcade/teste-ppu/frame_002501.png')==sha(base/'Arcade/preview/frame_002501.png')
assert sha(base/'build/regressao_ppu.wav')==sha(base/'build/referencia2.wav')
ref=list((base/'build/referencia2').glob('*.png'))
assert len(ref)==67 and all(sha(p)==sha(base/'build/regressao_ppu'/p.name) for p in ref)
a0=statistics.mean([fps[0],fps[3]]);a1=statistics.mean(fps[1:3])
print('FPS',fps,'mean',a0,a1,'delta%',100*(a1/a0-1))
print('Identical WAV, CPU counters and repeat captures. CRT and 67 reference frames OK.')
print('Changed HD samples:',[k for k in captures[1] if captures[0][k]!=captures[1][k]])
