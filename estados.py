"""Compara amostras da partida assistida com o interpretador local."""
from pathlib import Path
from hashlib import sha256

BUILD = Path(__file__).resolve().parent / 'build'

def verificar():
    for ext in ('png', 'wram.bin', 'vram.bin', 'oam.bin', 'cgram.bin'):
        files = sorted((BUILD / 'ref32').glob('*.' + ext))
        expected = 33 if ext == 'png' else 30
        if len(files) != expected:
            raise ValueError(f'{ext}: esperado {expected}, encontrado {len(files)}')
        for ref in files:
            target = BUILD / ('voo' if ext == 'png' else 'dumps') / ref.name
            if not ref.stat().st_size or sha256(ref.read_bytes()).digest() != sha256(target.read_bytes()).digest():
                raise ValueError(f'Amostra divergente: {ref.name}')
        print(ext, expected, 'OK')

if __name__ == '__main__':
    verificar()
