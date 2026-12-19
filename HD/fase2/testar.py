"""Reproduz as partidas em pastas isoladas sem gravar nos saves de jogo."""
from pathlib import Path
import tempfile,shutil,os,subprocess,sys

here=Path(__file__).resolve().parent
hd=here.parent
project=hd.parent
lab=project/'Laboratorio'
exe='RaidenTradSNESRecomp.exe'
def capture(folder,enabled,alternate):
    print('Capturando',folder,flush=True)
    out=here/folder
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=here) as temp:
        work=Path(temp)
        for f in hd.iterdir():
            if f.name==exe or f.suffix.lower() in ('.dll','.ini','.cfg'):
                shutil.copyfile(f,work/f.name)
        if enabled:shutil.copytree(hd/'pack',work/'pack')
        pad=project/'build/camp-pad.txt'
        script=here/'percurso.txt'
        if alternate:
            lines=pad.read_text().splitlines()
            pad=work/'pad.txt'
            pad.write_text('\n'.join(line.replace('B+Y+X+A','B') if int(line.split()[0])>=10500 else line for line in lines)+'\n')
            script=work/'vidas.txt'
            script.write_text('wait 2250\nforcepoke 1c57 03\n')
        env=dict(os.environ,RAIDEN_HD=str(int(enabled)),SNESRECOMP_APU_MASTER_CLOCK='0')
        env.pop('RAIDEN_AUDIT',None)
        if enabled:env['RAIDEN_AUDIT']='1'
        env['SNESRECOMP_DUMP_DIR']=str(out)
        args=[work/exe,'--rom',project/'rom/raiden.sfc','--input-script',pad,
              '--script',script,'--exit-at-frame','25001','--capture-out',out,
              '--capture-size','512x448' if enabled else '256x224',
              '--capture-from','10500' if alternate else '1800',
              '--capture-every','250' if alternate else '50']
        if not alternate:args+=['--capture-wav',out/'audio.wav']
        with (here/(folder+'.log')).open('wb') as log:
            subprocess.run(args,cwd=work,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
        if enabled:shutil.copyfile(work/'auditoria.bin',out/'auditoria.bin')

if __name__=='__main__':
    capture('original',False,False)
    capture('teste-hd',True,False)
    capture('sem-bombas-original',False,True)
    capture('alternativo',True,True)
    subprocess.run([sys.executable,lab/'laboratorio.py','--fase2','--test'],check=True)
    subprocess.run([sys.executable,here/'verificar.py'],check=True)
