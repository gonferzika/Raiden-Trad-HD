"""Teste de integração em cópias descartáveis. Execute com python Auditoria/testar.py."""
import os, shutil, struct, subprocess, tempfile, time
from pathlib import Path
from PIL import Image
import painel

ROOT = Path(__file__).resolve().parents[1]
HD = ROOT/'HD'
EXE = 'RaidenTradSNESRecomp.exe'

def partida(base, nome, monitor=True, falha=False, hd=True, trace=True):
    d = base/nome
    d.mkdir()
    for pattern in ('*.dll','*.ini','*.cfg', EXE):
        for f in HD.glob(pattern):
            shutil.copy(f, d)
    shutil.copytree(HD/'pack', d/'pack', ignore=shutil.ignore_patterns('unidades3.bin') if falha else None)
    (d/'saves').mkdir()
    for f in (ROOT/'Laboratorio/fase3/saves').glob('save8.sav*'):
        shutil.copy(f, d/'saves')
    (d/'teste.txt').write_text('wait 2\nloadstate 8\npress b 180\n')
    env = dict(os.environ, RAIDEN_HD=str(int(hd)), RAIDEN_MONITOR=str(int(monitor)),
               SNESRECOMP_APU_MASTER_CLOCK='0', RAIDEN_AUDIT=str(int(trace)))
    bot = nome=='bot'
    if not trace:
        env.pop('RAIDEN_AUDIT')
    cmd = [d/EXE,'--rom',ROOT/'rom/raiden.sfc','--script','teste.txt','--capture-size','512x448',
           '--capture-out','frames','--capture-from','4','--capture-every','4','--exit-at-frame','193',
           '--capture-wav','audio.wav']
    if bot:
        cmd = [d/EXE,'--rom',ROOT/'rom/raiden.sfc','--input-script',ROOT/'build/camp-pad.txt',
               '--script',HD/'bot.txt','--capture-out','frames','--capture-from','2700',
               '--capture-every','100','--exit-at-frame','3101']
    live = False
    with (d/'run.log').open('wb') as log:
        with subprocess.Popen(cmd, cwd=d, env=env, stdout=log, stderr=subprocess.STDOUT) as p:
            start = time.monotonic()
            while p.poll() is None:
                for csv in d.glob('Auditoria/*/eventos.csv'):
                    s = painel.Sessao(csv.parent)
                    s.atualizar()
                    if s.resumo[0] and not s.fim and p.poll() is None:
                        live = True
                if time.monotonic()-start > 180:
                    p.kill()
                    raise TimeoutError(nome)
                time.sleep(.03)
    msg = (d/'run.log').read_text(errors='replace')
    print(nome, p.returncode, live, flush=True)
    assert p.returncode == 0 and (bot or 'Loading slot' in msg), msg[-1600:]
    if monitor and hd:
        csv = next(d.glob('Auditoria/*/eventos.csv'))
        print(csv.read_text().splitlines()[-1],len(list(csv.parent.glob('*.png'))),flush=True)
        assert live
        s.atualizar()
        assert s.fim and s.resumo[1]>0 and not s.resumo[4]
        if not falha:
            assert not s.itens and s.resumo[2:4]==[0,0]
        if not trace:
            assert not (d/'auditoria.bin').exists()
    else:
        assert not (d/'Auditoria').exists()
    return d

def testar(base):
    normal = partida(base,'normal',trace=False)
    erro = partida(base,'falhas',falha=True)
    validar(erro)
    controle = partida(base,'controle',monitor=False, falha=True)
    partida(base,'original',hd=False,trace=False)
    files = list(erro.glob('frames/*.png'))
    assert files and (erro/'audio.wav').stat().st_size>44
    for f in files+[erro/'audio.wav',erro/'auditoria.bin']:
        assert f.read_bytes()==(controle/f.relative_to(erro)).read_bytes(), f
    print(len(files),'quadros, áudio e registro binário idênticos')
    partida(base,'bot',trace=False)

def validar(d):
    s = painel.Sessao(next(d.glob('Auditoria/*/eventos.csv')).parent)
    s.atualizar()
    ref = {}
    eventos = list(struct.iter_unpack('<I6H32s128s',(d/'auditoria.bin').read_bytes()))
    for q,slot,a,xy,n,hd,f,pal,raw in eventos:
        if not hd:
            ref.setdefault((f+1,a&511,n,pal,raw),[]).append((q,slot,a,xy))
    assert len(ref)==len(s.itens)>0
    assert s.resumo[1:]==[len(eventos),sum(map(len,ref.values())),len(ref),0]
    for r in s.itens.values():
        grupo = ref.pop(tuple(r[k] for k in ('fase','tile','tamanho','paleta','planos')))
        assert grupo[0]==(r['primeiro'],r['slot'],r['atributo'],(r['x']&255)+256*r['y'])
        assert grupo[-1][0]==r['ultimo'] and len(grupo)==r['ocorrencias']
        assert painel.sprite(r).getbbox()
        with Image.open(s.foto(r)) as img:
            assert img.size==(256,224) and img.getbbox()
    assert not ref
    painel.PASTA = d/'Auditoria'
    root = painel.tk.Tk()
    root.withdraw()
    app = painel.Painel(root)
    root.update()
    assert len(app.tabela.get_children())==len(s.itens)
    assert app.imagem.width()==512 and app.peca.width()==96
    app.busca.insert(0,'9999')
    app.lista()
    assert not app.tabela.get_children()
    root.destroy()

if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        testar(Path(tmp))
