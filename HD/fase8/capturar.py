"""Capturas de referência e auditoria da fase 8 em diretórios isolados."""
import os, shutil, subprocess, sys, tempfile, hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
HD = HERE.parent
ROOT = HD.parent
EXE = 'RaidenTradSNESRecomp.exe'
# Save slot 12 once to preserve the cadence of the reference runs.
def campanha(nome, hd=False, alternativo=False, fim=110000):
    out = HERE/nome
    out.mkdir(exist_ok=True)
    script = ['wait 2250','forcepoke 1c57 03']
    anterior = 2252
    # Savestate advances the script by two ticks. Keep the same cadence for
    # all references and store the effective frame in each dump's info.json.
    for f in range(93400,fim,50):
        script.extend([f'wait {f-anterior}', f'dump f{f}'])
        if f == 95100:
            script.append('savestate 12')
        anterior = f
    (out/'campanha.txt').write_text('\n'.join(script)+'\n')
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        work = Path(tmp)
        for f in HD.iterdir():
            if f.name==EXE or f.suffix in ('.dll','.ini','.cfg'):
                shutil.copy(f,work)
        (out/'build.sha256').write_text(hashlib.sha256((work/EXE).read_bytes()).hexdigest())
        pad = ROOT/'build/camp-pad.txt'
        if alternativo:
            lines=pad.read_text().splitlines()
            pad=out/'pad.txt'
            pad.write_text('\n'.join(line.replace('B+Y+X+A','B') if int(line.split()[0])>=93602 else line for line in lines)+'\n')
        env=dict(os.environ,RAIDEN_HD=str(int(hd)),SNESRECOMP_APU_MASTER_CLOCK='0',SNESRECOMP_DUMP_DIR=str(out))
        env.pop('RAIDEN_AUDIT',None)
        if hd:
            shutil.copytree(HD/'pack',work/'pack')
            env.update(RAIDEN_AUDIT='1',RAIDEN_MONITOR='1')
        args=[work/EXE,'--rom',ROOT/'rom/raiden.sfc','--input-script',pad,'--script',out/'campanha.txt',
              '--exit-at-frame',str(fim+1),'--capture-out',out,'--capture-size','512x448' if hd else '256x224',
              '--capture-from','1800' if nome=='final' else '93400','--capture-every','50','--capture-wav',out/'audio.wav']
        with (out/'execucao.log').open('wb') as log:
            subprocess.run(args,cwd=work,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
        if (work/'saves').exists():
            shutil.copytree(work/'saves',out/'saves',dirs_exist_ok=True)
        if hd:
            shutil.move(str(work/'auditoria.bin'),str(out/'auditoria.bin'))
            shutil.copytree(work/'Auditoria',out/'Auditoria',dirs_exist_ok=True)

if __name__=='__main__':
    campanha(sys.argv[1],'--hd' in sys.argv,'--alt' in sys.argv)


