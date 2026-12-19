from pathlib import Path
import tkinter as tk
from tkinter import ttk
from PIL import Image,ImageTk,ImageChops
import os,sys,subprocess,shutil,tempfile,queue,threading,re
D=Path(__file__).resolve().parent
HD=D.parent/'HD'
fase2='--fase2' in sys.argv
fase3='--fase3' in sys.argv
fase4='--fase4' in sys.argv
fase5='--fase5' in sys.argv
fase6='--fase6' in sys.argv
fase7='--fase7' in sys.argv
fase8='--fase8' in sys.argv
if fase8:D=D/'fase8'
if fase7:D=D/'fase7'
if fase6:D=D/'fase6'
if fase5:D=D/'fase5'
if fase4:D=D/'fase4'
if fase3:D=D/'fase3'
if fase2:D=D/'fase2'
EXE=D/'RaidenTradSNESRecomp.exe'
scenes={'Bomba':(4,'wait 24\npress y 6',112),'Rajadas':(4,'press b 160',60),
        'Mísseis':(5,'press b 170',52),'Explosões':(4,'wait 180',104),
        'Nave':(4,'press left 40\npress right 80\npress left 40',30),
        'Decolagem':(6,'wait 180',88),'Ponte':(1,'press b 180',56),
        'Fazenda':(7,'press b 180',56),'Base':(8,'press b 180',60),
        'Dupla':(2,'press b 180',80),'Chefe':(9,'press b 180',100),
        'Bônus':(3,'wait 180',124)}
if fase2:
 scenes={name:(slot,'press b 180' if slot<9 else 'wait 180',64)
         for slot,name in enumerate(('Entrada','Cidade','Jardim','Viaduto','Doca','Trilhos','Drones','Chefe','Bônus'),1)}
if fase3:
 scenes={name:(slot,'press b 180' if slot<9 else 'wait 180',64)
         for slot,name in enumerate(('Entrada','Pontes','Convés','Navio','Torres','Base','Arsenal','Chefe','Bônus'),1)}
if fase4:
 scenes={name:(slot,'press b 180' if slot<9 else 'wait 180',64)
         for slot,name in enumerate(('Deserto','Ruínas','Dutos','Bosque','Trilhas','Fortim','Chefe','Ponte','Transição','Bônus'),1)}
if fase5:
 scenes={name:(slot,'press b 180' if slot<10 else 'wait 180',64)
         for slot,name in enumerate(('Entrada','Hangares','Trilhos','Canais','Pista','Passarela','Blindado','Chefe','Combate','Cidade','Bônus','Saída'),1)}
if fase6:
 scenes={name:(slot,'press b 180' if slot<10 else 'wait 180',20 if slot==7 else 64)
         for slot,name in enumerate(('Oceano','Convés','Asteroides','Caças','Esquadra','Patrulha','Bomba','Chefe','Combate','Saída','Bônus','Fase 7'),1)}
if fase7:
 scenes={name:(slot,'press b 180' if slot<11 else 'wait 180',64)
         for slot,name in enumerate(('Entrada','Aproximação','Dutos','Estação','Passarela','Trilhos','Propulsão','Chefe','Reator','Combate','Bônus','Fase 8'),1)}
if fase8:
 scenes={name:(slot,'press b 180' if slot<10 else 'wait 180',64)
         for slot,name in enumerate(('Entrada','Canhões','Corredor','Crateras','Planalto','Hangar','Trilhos','Portão','Chefe','Núcleo','Fuga','Retorno'),1)}
def sync():
 for f in (HD/'pack').iterdir():
  if f.is_file() and f.suffix in ('.png','.bin','.txt'):
   shutil.copyfile(f,D/'pack'/f.name)
def script(slot,lines):
 for line in lines.lower().splitlines():
  if not re.fullmatch(r'(wait|press (?:left|right|up|down|a|b|x|y|l|r)(?:\+(?:left|right|up|down|a|b|x|y|l|r))*) [1-9]\d{0,2}',line):
   raise ValueError('Use wait 20 ou press b+right 30, um por linha.')
 return f'wait 2\nloadstate {slot}\n'+lines.lower()+'\n'
def run(code,hd,out=None):
 (D/'teste.txt').write_text(code,encoding='ascii')
 args=[EXE,'--rom',HD.parent/'rom/raiden.sfc','--script','teste.txt']
 if out:args+=['--capture-out',out,'--capture-size','1024x896','--capture-from','4','--capture-every','4','--exit-at-frame','193']
 log=D/('hd.log' if hd else 'snes.log')
 with log.open('wb') as f:
  proc=subprocess.Popen(args,cwd=D,env=dict(os.environ,RAIDEN_HD=str(int(hd)),SNESRECOMP_APU_MASTER_CLOCK='0'),stdout=f,stderr=f)
  if out:
   try:rc=proc.wait(timeout=45)
   except subprocess.TimeoutExpired:
    proc.kill();proc.wait();raise
   if rc or '*** Loading slot' not in log.read_text(errors='ignore'):raise RuntimeError('Confira '+log.name)
 return proc
def render(code):
 sync()
 frames=[]
 with tempfile.TemporaryDirectory(dir=D) as tmp:
  for hd in (False,True):
   folder=Path(tmp)/str(int(hd))
   run(code,hd,folder)
   group=[]
   for i in range(4,193,4):
    with Image.open(folder/f'frame_{i:06}.png') as img:
     group.append(img.convert('RGB').resize((512,448),Image.Resampling.LANCZOS))
   frames.append(group)
 return frames
if __name__=='__main__' and '--test' in sys.argv:
 for name,(slot,lines,at) in scenes.items():
  if "--slot" in sys.argv and slot!=int(sys.argv[sys.argv.index("--slot")+1]):continue
  orig,hd=render(script(slot,lines))
  hits=dict(re.findall(r'RD-PPU\] (\w+) pixels=(\d+)',(D/'hd.log').read_text(errors='ignore')))
  events=re.findall(r'\[(?:UNIT|F01)\] (\w+)=(\d+)',(D/'hd.log').read_text(errors='ignore'))
  print(name,{t for _,k,t,*_ in map(str.split,(HD/'efeitos/efeitos.txt').read_text().splitlines()) if int(hits.get(k,0))},[key for key,num in events if int(num)],flush=True)
  assert ImageChops.difference(orig[at//4-1],hd[at//4-1]).getbbox()
  if name==next(iter(scenes)):
   for label,group in [('Original',orig),('HD',hd)]:group[at//4-1].save(D/(label+'.png'))
  for label,group in [('Original',orig),('HD',hd)]:group[at//4-1].save(D/(label+str(slot)+'-'+str(at)+'.png'))
 sys.exit()
root=tk.Tk()
root.title('Raiden Trad    /    Laboratório de efeitos')
bg='#101826';fg='#edf4ff';muted='#a5bdd4';accent='#62dfca'
root.configure(bg=bg,padx=18,pady=14)
root.option_add('*Font','{Segoe UI} 10')
def label(parent,text,color=fg,size=10):
 return tk.Label(parent,text=text,fg=color,bg=bg,font=('Segoe UI',size,'bold'))
def row():
 r=tk.Frame(root,bg=bg);r.pack(fill='x',pady=3);return r
def button(p,name,fn,primary=False):
 b=tk.Button(p,text=name,command=fn,relief='flat',bd=0,padx=12,pady=5,bg=accent if primary else '#263951',fg=bg if primary else fg,activebackground='#bcece6')
 b.pack(side='left',padx=(0,6));return b
frames=None;busy=False;playing=False;game=None;idx=0;messages=queue.Queue()
def show(n):
 global idx
 if not frames:return
 idx=int(float(n))%48
 slider.set(idx)
 for panel,seq in zip(panels,frames):
  panel.photo=ImageTk.PhotoImage(seq[idx]);panel.config(image=panel.photo)
 count.config(text=f'Quadro {4+4*idx:03d}  /  192')
def play(flag):
 global playing
 playing=flag
 toggle.config(text='Pausar' if flag else 'Repetir')
def tick():
 if playing:show(idx+1)
 root.after(120,tick)
def step(n):
 play(False);show(idx+n)
def ready():
 if busy:return False
 if game and game.poll() is None:
  status.config(text='Feche o jogo livre para iniciar outro teste.');return False
 return True
def compare():
 global busy,frames
 if not ready():return
 try:code=script(slot,editor.get('1.0','end').strip())
 except ValueError as ex:status.config(text=str(ex));return
 play(False);busy=True;frames=None
 status.config(text='Gerando as duas versões no jogo…')
 def worker():
  try:messages.put(render(code))
  except Exception as ex:messages.put(ex)
 threading.Thread(target=worker,daemon=True).start()
 root.after(120,poll)
def poll():
 global busy,frames
 if messages.empty():root.after(120,poll);return
 busy=False;result=messages.get()
 if isinstance(result,Exception):status.config(text=str(result));return
 frames=result;show(max(0,at//4-1))
 status.config(text='Mesmo instante nas duas versões   •   Amostras a cada 4 quadros')
 play(True)
def select(name):
 global slot,at
 if not ready():return
 slot,lines,at=scenes[name]
 title.config(text=name)
 editor.delete('1.0','end');editor.insert('1.0',lines)
 compare()
def manual(hd):
 global game
 if not ready():return
 play(False)
 try:
  sync();game=run(script(slot,''),hd)
  status.config(text='Setas para mover   •   Z dispara   •   A lança a bomba   •   Feche o jogo para voltar')
 except Exception as ex:status.config(text=str(ex))
r=row();label(r,'RAIDEN  /  LAB',accent,14).pack(side='left',padx=(0,24))
split=6 if fase5 or fase6 or fase7 or fase8 else 5
for name in list(scenes)[:split]:button(r,name,lambda n=name:select(n))
title=label(r,'',accent,13);title.pack(side='right')
r=row();label(r,'FASE 08' if fase8 else 'FASE 07' if fase7 else 'FASE 06' if fase6 else 'FASE 05' if fase5 else 'FASE 04' if fase4 else 'FASE 03' if fase3 else 'FASE 02' if fase2 else 'FASE 01',muted).pack(side='left',padx=(0,26))
for name in list(scenes)[split:]:button(r,name,lambda n=name:select(n))
if fase2:button(r,'Galeria do bot',lambda:os.startfile(HD/'fase2/Comparar.html'))
if fase3:button(r,'Galeria do bot',lambda:os.startfile(HD/'fase3/Comparar.html'))
if fase4:button(r,'Galeria do bot',lambda:os.startfile(HD/'fase4/Comparar.html'))
if fase8:button(r,'Galeria do bot',lambda:os.startfile(HD/'fase8/Comparar.html'))
if fase7:button(r,'Galeria do bot',lambda:os.startfile(HD/'fase7/Comparar.html'))
if fase6:button(r,'Galeria do bot',lambda:os.startfile(HD/'fase6/Comparar.html'))
if fase5:button(r,'Galeria do bot',lambda:os.startfile(HD/'fase5/Comparar.html'))
r=row();panels=[]
for name,color in [('ORIGINAL   /   SNES',muted),('REMASTER   /   HD',accent)]:
 col=tk.Frame(r,bg=bg);col.pack(side='left',padx=4)
 label(col,name,color).pack(anchor='w')
 panel=tk.Label(col,bg='black',bd=0);panel.pack()
 panel.photo=ImageTk.PhotoImage(Image.open(D/('Original.png' if not panels else 'HD.png')))
 panel.config(image=panel.photo);panels.append(panel)
r=row();toggle=button(r,'Repetir',lambda:play(not playing),True)
button(r,'−4',lambda:step(-1));button(r,'+4',lambda:step(1))
count=label(r,'Quadro 112  /  192',muted);count.pack(side='right')
slider=tk.Scale(r,from_=0,to=47,orient='horizontal',showvalue=False,bg=bg,troughcolor='#304762',activebackground=accent,highlightthickness=0,bd=0,command=lambda n:show(n) if int(n)!=idx else None)
slider.pack(side='left',fill='x',expand=True,padx=12)
slider.bind('<Button-1>',lambda e:play(False))
r=row();editor=tk.Text(r,width=26,height=3,font=('Consolas',11),bg='#1c2a40',fg=fg,insertbackground=fg,relief='flat',padx=6,pady=4);editor.pack(side='left',padx=(0,10))
button(r,'Gerar comparação',compare,True)
button(r,'Jogar HD',lambda:manual(True));button(r,'Jogar original',lambda:manual(False))
label(r,'Z dispara  •  A lança a bomba\nSetas movimentam a nave',muted).pack(side='right')
status=label(row(),'',accent);status.pack(side='left')
root.protocol('WM_DELETE_WINDOW',lambda:status.config(text='Aguarde o fim da captura para fechar.') if busy else root.destroy())
select(next(iter(scenes)));tick();root.mainloop()
