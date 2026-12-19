"""Conferência dos dados físicos, OAM, imagens e sessões do monitor."""
from pathlib import Path
import hashlib, json, wave, sys, re
import numpy as np
from PIL import Image, ImageChops
from capturar import ROOT, HERE, HD, EXE
sys.path.insert(0,str(ROOT/'Auditoria'))
from painel import Sessao

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def audio(p):
    with wave.open(str(p/'audio.wav')) as f:
        return [f.getnchannels(),f.getsampwidth(),f.getframerate(),f.getnframes(),
                hashlib.sha256(f.readframes(f.getnframes())).hexdigest()]

def img(folder,frame):
    return folder/f'frame_{frame:06d}.png'

def registros(folder):
    # 176 bytes: frame, slot, flags, xy, size, coverage, stage, palette, planes
    path=folder/'auditoria.bin'
    a=np.memmap(path,mode='r',dtype='<u2').reshape(-1,88)
    assert len(a) and not a[:,1].any()
    return a

def conferir(nome,alt=False,preliminar=False):
    ref=HERE/('base-alt' if alt else 'base')
    original=HERE/('original-alt' if alt else 'original')
    atual=HERE/nome
    for p in (ref,original,atual):
        assert '"event":"exit","frame":49001' in (p/'execucao.log').read_text(errors='replace'),p
    if not preliminar:
        assert (atual/'build.sha256').read_text()==digest(HD/EXE)
    med={}
    med['audio']=audio(atual)
    assert med['audio']==audio(original)==audio(ref)
    for ext in ('wram.bin','oam.bin','vram.bin','cgram.bin','regs.json','info.json','apu.tsv','dma.tsv','ppuw.tsv'):
        diffs=[n for n in range(35200,49000,50) if digest(original/f'f{n}.{ext}')!=digest(atual/f'f{n}.{ext}')]
        assert not diffs,(ext,diffs[:10])
    med['estados']=276
    ant=registros(ref)
    arr=registros(atual)
    med['regressao']=[]
    for f in range(3):
        a=ant[ant[:,7]==f]
        b=arr[arr[:,7]==f]
        assert np.array_equal(a,b) and len(a) and a[:,6].all(),f
        med['regressao'].append(int(len(a)))
    frames=range(1800,35521,50)
    alterados=[n for n in frames if digest(img(ref,n))!=digest(img(atual,n))]
    assert not alterados,alterados[:10]
    med['imagens_anteriores']=len(frames)
    for inicio,fim,pasta in [(1800,10500,'fase1/teste-hd'),(10500,24700,'fase2/teste-hd'),(24700,35550,'fase3/final-hd')]:
        for q in range(inicio,fim,50):
            assert digest(img(HD/pasta,q))==digest(img(atual,q)),(pasta,q)
    log=(atual/'execucao.log').read_text(errors='replace')
    med['unidades']={int(k):int(v) for k,v in re.findall(r'\[UNIT\] (\d+)=(\d+)',log) if int(k)>=38}
    for n in range(35550,49001,50):
        for p in (original,atual):
            with Image.open(img(p,n)) as im:
                assert im.size==((256,224) if p==original else (512,448))
                im.verify()
    a=ant[ant[:,7]==3]
    b=arr[arr[:,7]==3]
    # Compare payload in slot order. Restoring the HUD can expose extra sprites.
    def ordenar(m):
        key=m[:,0].astype('int64')*128+m[:,2]
        idx=np.argsort(key)
        assert len(np.unique(key))==len(key)
        return key[idx],m[idx]
    ka,a=ordenar(a)
    kb,b=ordenar(b)
    offsets=np.searchsorted(kb,ka)
    assert (offsets<len(kb)).all() and np.array_equal(ka,kb[offsets])
    assert np.array_equal(a[:,:6],b[offsets,:6]) and np.array_equal(a[:,7:],b[offsets,7:])
    extra=b[~np.isin(kb,ka)]
    med['extras_interface']=int(len(extra))
    if len(extra):
        print('Extras',np.unique(extra[:,3]&511,return_counts=True))
        # BG3 rows 1, 2 and 26. PPU line 1 maps to screen row 0.
        hud=[(24,7,72,15),(16,15,40,23),(16,207,40,215)]
        for q,_,slot,a,xy,size,covered,f in extra[:,:8].tolist():
            x,y=xy%256,xy//256
            if y>=224:y-=256
            assert covered==3 and any(x<r and x+size>l and y<b and y+size>t for l,t,r,b in hud),(q,x,y)
    if not preliminar:
        assert len(extra)==(10 if alt else 4)
    med.update(quadros=len(np.unique(b[:,0])),inicio=int(b[0,0]),fim=int(b[-1,0]),
               aparicoes=len(b),sem_hd=int((b[:,6]==0).sum()),fase_final=int(arr[-1,7])+1)
    s=Sessao(next(atual.glob('Auditoria/*/eventos.csv')).parent)
    s.atualizar()
    assert s.fim and s.resumo==[49001,len(arr),int((arr[:,6]==0).sum()),len(s.itens),0],s.resumo
    gaps=[r for r in s.itens.values() if r['fase']==4]
    assert sum(r['ocorrencias'] for r in gaps)==med['sem_hd']
    print(nome,med,flush=True)
    if gaps:
        print('Sem HD',[(r['tile'],r['primeiro'],r['ocorrencias']) for r in gaps][:20])
    assert not gaps
    assert med['inicio']==35521 and med['fim']==(49001 if alt else 47132)
    assert med['fase_final']==(4 if alt else 5)
    return med

if __name__=='__main__':
    if len(sys.argv)>1:
        for nome in sys.argv[1:]:
            conferir(nome,nome.endswith('-alt'),nome.startswith('final-'))
    else:
        dados={nome:conferir(nome,nome.endswith('-alt')) for nome in ('validado','validado-alt')}
        assert all(sum(m['unidades'][k] for m in dados.values())>0 for k in range(38,59))
        lab=ROOT/'Laboratorio'
        for p in [ROOT/'build',lab,*[lab/f'fase{i}' for i in (2,3,4)]]:
            assert digest(p/EXE)==digest(HD/EXE)
        for i in range(1,11):
            assert (lab/f'fase4/saves/save{i}.sav').stat().st_size>0
            with Image.open(lab/f'fase4/Original{i}-64.png') as a,Image.open(lab/f'fase4/HD{i}-64.png') as b:
                assert ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox()
        dados.update(laboratorio=10,executavel=digest(HD/EXE))
        (HERE/'resultados.json').write_text(json.dumps(dados,indent=2))
