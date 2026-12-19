"""Conferência dos dados físicos, OAM, imagens e sessões do monitor."""
from pathlib import Path
import gzip, hashlib, json, wave, sys, re
import numpy as np
from PIL import Image, ImageChops
from capturar import ROOT, HERE, HD, EXE
sys.path.insert(0,str(ROOT/'Auditoria'))
from painel import Sessao

def digest(path):
    with (path.open('rb') if path.exists() else gzip.open(str(path)+'.gz','rb')) as f:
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
    if path.is_file():
        a=np.memmap(path,mode='r',dtype='<u2').reshape(-1,88)
    else:
        with gzip.open(str(path)+'.gz','rb') as stream:
            a=np.frombuffer(stream.read(),dtype='<u2').reshape(-1,88)
    assert len(a)
    return a

def frames32(m):
    return m[:,0].astype('int64')+m[:,1].astype('int64')*65536

def conferir(nome,alt=False,preliminar=False):
    ref=HERE/('base-alt' if alt else 'base')
    original=HERE/('original-alt' if alt else 'original')
    atual=HERE/nome
    for p in (ref,original,atual):
        assert '"event":"exit","frame":110001' in (p/'execucao.log').read_text(errors='replace'),p
    if not preliminar:
        assert (atual/'build.sha256').read_text()==digest(HD/EXE)
    med={}
    med['audio']=audio(atual)
    trecho=audio(original)
    assert trecho==audio(ref)
    if alt:
        assert med['audio']==trecho
    else:
        # The campaign starts capturing at 1800 to check earlier levels.
        # Original references span 1800..96001 and 93400..110001.
        inicio=audio(HD/'fase7/final')
        assert inicio[:3]==trecho[:3]==med['audio'][:3]
        with wave.open(str(atual/'audio.wav')) as w:
            assert max(inicio[3],trecho[3])<=w.getnframes()<=inicio[3]+trecho[3]
            assert hashlib.sha256(w.readframes(inicio[3])).hexdigest()==inicio[4]
            w.setpos(w.getnframes()-trecho[3])
            assert hashlib.sha256(w.readframes(trecho[3])).hexdigest()==trecho[4]
    for ext in ('wram.bin','oam.bin','vram.bin','cgram.bin','regs.json','info.json','apu.tsv','dma.tsv','ppuw.tsv'):
        diffs=[n for n in range(93400,110000,50) if digest(original/f'f{n}.{ext}')!=digest(atual/f'f{n}.{ext}')]
        assert not diffs,(ext,diffs[:10])
    med['estados']=332
    ant=registros(ref)
    arr=registros(atual)
    med['regressao']=[]
    for f in range(7):
        a=ant[ant[:,7]==f]
        b=arr[arr[:,7]==f]
        assert np.array_equal(a,b) and len(a) and a[:,6].all(),f
        med['regressao'].append(int(len(a)))
    frames=range(93400 if alt else 1800,93602,50)
    manifest=atual/'regressao.csv'
    hashes=dict(line.split(';') for line in manifest.read_text().splitlines()) if manifest.exists() else {}
    def captura(n):
        path=img(atual,n)
        return digest(path) if path.exists() else hashes[str(n)]
    alterados=[n for n in frames if digest(img(ref if alt else HD/"fase7/final",n))!=captura(n)]
    assert not alterados,alterados[:10]
    med['imagens_anteriores']=len(frames)
    for inicio,fim,pasta in [] if alt else [(1800,10500,'fase1/teste-hd'),(10500,24700,'fase2/teste-hd'),(24700,35550,'fase3/final-hd')]:
        for q in range(inicio,fim,50):
            assert digest(img(HD/pasta,q))==captura(q),(pasta,q)
    log=(atual/'execucao.log').read_text(errors='replace')
    med['unidades']={int(k):int(v) for k,v in re.findall(r'\[UNIT\] (\d+)=(\d+)',log) if int(k)>=82}
    if not preliminar:
        assert '[F05] duplicate_hulls=0\n' in log
        med['faixas']={int(k):int(v) for k,v in re.findall(r'\[F08\] layer(\d+)=(\d+)',log)}
        med['estrelas']=int(re.search(r'\[F08\] sky=(\d+)',log)[1])
        med['retorno']=int(re.search(r'\[F08\] return=(\d+)',log)[1])
        assert (med['retorno']>0)==(not alt)
        assert med['estrelas']>0
        assert len(med['faixas'])==9 and min(med['faixas'].values())>0
    for n in range(93400,110001,50):
        for p in (original,atual):
            source=img(p,n)
            if not source.exists() and p==atual and str(n) in hashes:
                source=img(HD/'fase7/final',n)
                assert digest(source)==hashes[str(n)]
            with Image.open(source) as im:
                assert im.size==((256,224) if p==original else (512,448))
                im.verify()
    a=ant[ant[:,7]==7]
    b=arr[arr[:,7]==7]
    med['sem_hd_antes']=int((a[:,6]==0).sum())
    # Compare payload in slot order. Restoring the HUD can expose extra sprites.
    def ordenar(m):
        key=frames32(m)*128+m[:,2]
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

    med.update(quadros=len(np.unique(frames32(b))),inicio=int(kb[0]//128),fim=int(kb[-1]//128),
               aparicoes=len(b),sem_hd=int((b[:,6]==0).sum()),fase_final=int(arr[-1,7])+1)
    s=Sessao(next(atual.glob('Auditoria/*/eventos.csv')).parent)
    s.atualizar()
    assert s.fim and s.resumo==[110001,len(arr),int((arr[:,6]==0).sum()),len(s.itens),0],s.resumo
    gaps=[r for r in s.itens.values() if r['fase']==8]
    assert sum(r['ocorrencias'] for r in gaps)==med['sem_hd']
    print(nome,med,flush=True)
    if gaps:
        print('Sem HD',[(r['tile'],r['primeiro'],r['ocorrencias']) for r in gaps][:20])
    assert not gaps
    assert med['inicio']==93602 and med['quadros']==med['fim']-med['inicio']+1
    if alt:
        assert med['fim']==110001
    else:
        assert med['fim']+1==int(frames32(arr[arr[:,7]==8]).min())
        assert 105802<=med['fim']<105852
    med['pendencias_encerramento']=int(((arr[:,7]==8)&(arr[:,6]==0)).sum())
    assert med['pendencias_encerramento']==s.resumo[2]==0
    fim_ref=ant[ant[:,7]==8]
    fim_hd=arr[arr[:,7]==8]
    med['aparicoes_encerramento']=len(fim_hd)
    assert np.array_equal(fim_ref[:,:6],fim_hd[:,:6]) and np.array_equal(fim_ref[:,7:],fim_hd[:,7:])
    assert not (arr[:,7]>8).any()
    assert med['fase_final']==(8 if alt else 9)
    return med

if __name__=='__main__':
    if len(sys.argv)>1:
        for nome in sys.argv[1:]:
            conferir(nome,nome.endswith('-alt'),nome.startswith('validado'))
    else:
        dados={nome:conferir(nome,nome.endswith('-alt')) for nome in ('final','final-alt')}
        assert all(sum(m['unidades'][k] for m in dados.values())>0 for k in range(82,87))
        lab=ROOT/'Laboratorio'
        for p in [ROOT/'build',lab,*[lab/f'fase{i}' for i in (2,3,4,5,6,7,8)]]:
            assert digest(p/EXE)==digest(HD/EXE)
        for i in range(1,13):
            assert (lab/f"fase8/saves/save{i if i<12 else 'quick'}.sav").stat().st_size>0
            with Image.open(lab/f'fase8/Original{i}-64.png') as a,Image.open(lab/f'fase8/HD{i}-64.png') as b:
                assert ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox()
        logs=list((lab/'fase8/Auditoria').glob('*/eventos.csv'))
        assert len(logs)>=12
        for arquivo in logs:
            linha=arquivo.read_text(encoding='utf-8-sig').splitlines()[-1].split(';')
            assert linha[:2]==['fim','193'] and linha[3:6]==['0']*3,linha
        dados.update(laboratorio=12,executavel=digest(HD/EXE))
        (HERE/'resultados.json').write_text(json.dumps(dados,indent=2))

