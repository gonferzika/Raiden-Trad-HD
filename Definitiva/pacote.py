from captura import *
import hashlib,shutil,zipfile
def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
import tempfile
# Package from clean sources. Keep profiles, logs and saves in the live install.
staging=tempfile.TemporaryDirectory(dir=D)
bundle=Path(staging.name)/'Raiden Trad HD'
game=bundle/'Jogo'
license_dir=bundle/'Licencas'
game.mkdir(parents=True,exist_ok=True)
license_dir.mkdir(exist_ok=True)
for name in ['Iniciar.exe','Guia.txt','Assistir-Bot.cmd']:shutil.copyfile(D/name,bundle/name)
for src,dest in [('snesrecomp/LICENSE','SNESRecomp.txt'),('kits/SDL3-3.4.22/LICENSE.txt','SDL3.txt'),('kits/zlib/LICENSE','zlib.txt')]:
 shutil.copyfile(R/src,license_dir/dest)
for name in ['RaidenTradSNESRecomp.exe','config.ini','keybinds.ini','libzlib.dll','SDL3.dll']:
 shutil.copyfile(D/name,game/name)
for src in [R/'rom/raiden.sfc',R/'build/camp-pad.txt',R/'HD/bot.txt']:shutil.copyfile(src,game/src.name)
shutil.copytree(D/'pack',game/'pack',dirs_exist_ok=True)
files=sorted(p for p in bundle.rglob('*') if p.is_file() and p!=bundle/'SHA256.txt')
assert not any(p.suffix=='.sav' or p.name in ('preferencias.txt','rom.cfg') for p in files)
manifest=bundle/'SHA256.txt'
manifest.write_text(''.join(sha(p)+'  '+p.relative_to(bundle).as_posix()+'\n' for p in files))
archive=D/'Raiden-Trad-HD-Windows.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
 for p in files+[manifest]:z.write(p,p.relative_to(bundle.parent))
print(len(files),archive.stat().st_size,sha(archive))

live=D/bundle.name
for p in files:
 dest=live/p.relative_to(bundle)
 if dest.exists() and dest.name in ('config.ini','keybinds.ini'):continue
 if not dest.exists() or sha(dest)!=sha(p):
  dest.parent.mkdir(exist_ok=True,parents=True)
  try:shutil.copyfile(p,dest)
  except PermissionError:
   if dest.name!='RaidenTradSNESRecomp.exe':raise
   backup=D/('anterior-'+sha(dest)[:16]+'.exe')
   dest.rename(backup)
   try:shutil.copyfile(p,dest)
   except:
    backup.replace(dest)
    raise
(live/'SHA256.txt').write_text(''.join(sha(live/p.relative_to(bundle))+'  '+p.relative_to(bundle).as_posix()+'\n' for p in files))
staging.cleanup()
