"""Compacta os registros binários depois da validação da fase 8."""
import hashlib, gzip, shutil
from capturar import HERE
if __name__=='__main__':
    if not (HERE/'resultados.json').is_file():raise RuntimeError('Execute verificar.py')
    for name in ('base','base-alt','final','final-alt'):
        src=HERE/name/'auditoria.bin'
        if not src.exists():continue
        if src.resolve()!=src:raise ValueError(src)
        dest=src.with_suffix('.bin.gz')
        with src.open('rb') as inp,gzip.open(dest,'wb',compresslevel=1) as out:
            shutil.copyfileobj(inp,out,1024*1024)
        with src.open('rb') as a,gzip.open(dest,'rb') as b:
            if hashlib.file_digest(a,'sha256').digest()!=hashlib.file_digest(b,'sha256').digest():
                raise IOError(dest)
        print(name,src.stat().st_size-dest.stat().st_size,flush=True)
        src.unlink()
