"""Guarda hashes das capturas que já existem na fase 7."""
from capturar import HERE,HD
import time,hashlib
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
dest=HERE/'final'
dest.mkdir(exist_ok=True)
assert dest.resolve()==dest and dest.parent==HERE
manifest=dest/'regressao.csv'
limit=time.time()+4800
with manifest.open('a') as out:
    for n in range(1800,93600,50):
        p=dest/f'frame_{n:06}.png'
        while not (dest/f'frame_{n+50:06}.png').exists():
            if time.time()>limit:raise TimeoutError(p)
            time.sleep(1)
        ref=HD/'fase7/final'/p.name
        if p.exists() and p.resolve()==p and p.read_bytes()==ref.read_bytes():
            h=sha(p)
            print(n,h,sep=';',file=out,flush=True)
            if h==sha(ref)==sha(p):p.unlink()

