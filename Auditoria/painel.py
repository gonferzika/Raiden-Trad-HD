"""Leitor incremental do monitor gráfico de Raiden Trad HD."""
import os
import time
import tkinter as tk
from tkinter import ttk
from pathlib import Path
from PIL import Image, ImageTk

ROOT = Path(__file__).resolve().parents[1]
PASTA = ROOT/'HD'/'Auditoria'
AUTO = 'Seguir a partida mais recente'

class Sessao:
    def __init__(self, pasta):
        self.pasta = pasta
        self.arquivo = pasta/'eventos.csv'
        self.pos = 0
        self.itens = {}
        self.resumo = [0]*5
        self.fim = False
        self.campos = []

    def atualizar(self):
        inicio = self.pos
        with self.arquivo.open('rb') as arq:
            arq.seek(inicio)
            while True:
                linha = arq.readline()
                if not linha.endswith(b'\n'):
                    break
                dados = linha.decode('ascii').strip().split(';')
                if dados[0]=='tipo':
                    self.campos = dados
                elif dados[0]=='sprite':
                    item = dict(zip(self.campos[6:17], map(int, dados[6:17])))
                    item.update(paleta=bytes.fromhex(dados[17]), planos=bytes.fromhex(dados[18]))
                    self.itens[item['id']] = item
                elif dados[0] in ('parcial','fim'):
                    self.resumo = list(map(int,dados[1:6]))
                    self.fim = dados[0]=='fim'
                self.pos = arq.tell()
        return inicio != self.pos

    def foto(self, item):
        return self.pasta/f"quadro_{item['primeiro']:08d}.png"

def sprite(r):
    n = r['tamanho']
    if n not in (8,16):
        raise ValueError('Tamanho não suportado')
    data, pal = r['planos'], r['paleta']
    cores = []
    for i in range(16):
        v = int.from_bytes(pal[2*i:2*i+2],'little')
        cores.append(tuple(((v>>s)&31)*255//31 for s in (0,5,10))+(255 if i else 0,))
    img = Image.new('RGBA',(n,n))
    for y in range(n):
        for x in range(n):
            base = (2*(y//8)+x//8)*32+2*(y%8)
            indice = sum(((data[base+b]>>(7-x%8))&1)<<i for i,b in enumerate((0,1,16,17)))
            u = n-1-x if r['atributo']&0x4000 else x
            v = n-1-y if r['atributo']&0x8000 else y
            img.putpixel((u,v),cores[indice])
    return img

class Painel:
    def __init__(self, root):
        self.root = root
        self.sessao = None
        root.title('Raiden Trad HD   /   Auditoria gráfica')
        root.configure(bg='#101723',padx=18,pady=14)
        root.columnconfigure(0,weight=1)
        root.rowconfigure(4,weight=1)
        def label(text,row,col=0,**kw):
            w = tk.Label(root,text=text,bg='#101723',fg=kw.pop('fg','#dce9f5'),
                         font=('Segoe UI',kw.pop('size',11)),justify='left',**kw)
            w.grid(row=row,column=col,sticky='w',pady=5)
            return w
        label('RAIDEN TRAD    /    AUDITORIA HD',0,size=16,fg='#65e6cc')
        self.estado = label('Aguardando partida',0,1)
        self.combo = ttk.Combobox(root,state='readonly',width=47,values=[AUTO])
        self.combo.grid(row=1,column=0,sticky='ew',padx=(0,16))
        self.combo.current(0)
        self.combo.bind('<<ComboboxSelected>>',lambda e:self.ler())
        self.pasta = ttk.Button(root,text='Abrir pasta da sessão',command=self.abrir)
        self.pasta.grid(row=1,column=1,sticky='w')
        self.contagem = label('Inicie Jogar-HD.cmd ou Assistir-Bot.cmd para acompanhar a partida.',2)
        self.contagem.grid(columnspan=2)
        filtros = ttk.Frame(root)
        filtros.grid(row=3,column=0,sticky='w',pady=7)
        self.fase = ttk.Combobox(filtros,state='readonly',values=['Todas as fases'],width=17)
        self.fase.current(0)
        self.fase.pack(side='left')
        self.fase.bind('<<ComboboxSelected>>',lambda e:self.lista())
        ttk.Label(filtros,text='  Tile  ').pack(side='left')
        self.busca = ttk.Entry(filtros,width=8)
        self.busca.pack(side='left')
        self.busca.bind('<KeyRelease>',lambda e:self.lista())
        label('Primeira aparição  /  imagem original',3,1,fg='#65e6cc')
        box = ttk.Frame(root)
        box.grid(row=4,column=0,sticky='nsew',padx=(0,16))
        self.tabela = ttk.Treeview(box,columns=('id','fase','tile','tamanho','ocorrencias','ultimo'),
                                   show='headings',selectmode='browse',height=15)
        for col,titulo,w in zip(self.tabela['columns'],('ID','Fase','Tile','Pixels','Vezes','Último'),(50,54,58,60,82,80)):
            self.tabela.heading(col,text=titulo)
            self.tabela.column(col,width=w,anchor='center')
        barra = ttk.Scrollbar(box,command=self.tabela.yview)
        self.tabela.configure(yscrollcommand=barra.set)
        barra.pack(side='right',fill='y')
        self.tabela.pack(fill='both',expand=True)
        self.tabela.bind('<<TreeviewSelect>>',lambda e:self.detalhe())
        self.tela = tk.Canvas(root,width=512,height=448,bg='#080e16',highlightthickness=0)
        self.tela.grid(row=4,column=1,sticky='n')
        self.info = label('',5,size=10)
        self.info.grid(columnspan=2)
        self.ciclo()

    def abrir(self):
        if self.sessao:
            os.startfile(self.sessao.pasta)

    def ciclo(self):
        try:
            self.ler()
        except (OSError,ValueError,KeyError,IndexError):
            self.estado.config(text='Não foi possível ler esta sessão')
        self.root.after(800,self.ciclo)

    def ler(self):
        pastas = sorted((p.parent.name for p in PASTA.glob('*/eventos.csv')),reverse=True)
        self.combo['values'] = [AUTO]+pastas
        escolha = self.combo.get()
        if escolha not in pastas:
            self.combo.current(0)
            escolha = pastas[0] if pastas else None
        if not escolha:
            return
        if not self.sessao or self.sessao.pasta.name != escolha:
            self.sessao = Sessao(PASTA/escolha)
            self.tabela.delete(*self.tabela.get_children())
            self.fase.current(0)
            self.busca.delete(0,'end')
            self.detalhe()
        s = self.sessao
        if s.atualizar():
            q,v,m,u,e = s.resumo
            self.contagem.config(text=f'Quadro {q}      •      Aparições {v}      •      Sem HD {m}      •      Variantes {u}      •      Erros {e}')
            self.fase['values'] = ['Todas as fases']+[f'Fase {i}' for i in sorted({r['fase'] for r in s.itens.values()})]
            self.lista()
        estado = 'Encerrada' if s.fim else 'Ao vivo' if time.time()-s.arquivo.stat().st_mtime<10 else 'Sem atualização'
        self.estado.config(text=estado+'   /   '+escolha[:19])

    def lista(self):
        if not self.sessao:
            return
        for r in self.sessao.itens.values():
            key = str(r['id'])
            ok = self.fase.get() in ('Todas as fases',f"Fase {r['fase']}") and str(r['tile']).startswith(self.busca.get().strip())
            if ok:
                valores = [r[k] for k in self.tabela['columns']]
                if self.tabela.exists(key):
                    self.tabela.item(key,values=valores)
                else:
                    self.tabela.insert('','end',iid=key,values=valores)
            elif self.tabela.exists(key):
                self.tabela.delete(key)
        linhas = self.tabela.get_children()
        if linhas and not self.tabela.selection():
            self.tabela.selection_set(linhas[0])
        if not linhas:
            self.detalhe()

    def detalhe(self):
        self.tela.delete('all')
        self.info.config(text='')
        sel = self.tabela.selection()
        if not sel:
            self.tela.create_text(256,224,text='Nenhuma variante nesta seleção',fill='#9cb8cf')
            return
        r = self.sessao.itens[int(sel[0])]
        x,y,n = r['x'],r['y'],r['tamanho']
        if y >= 224:
            y -= 256
        self.info.config(text=f"Quadro {r['primeiro']}    •    Posição ({x}, {y})    •    Slot {r['slot']}    •    Atributo {r['atributo']:04X}    •    Paleta {(r['atributo']>>9)&7}")
        try:
            with Image.open(self.sessao.foto(r)) as img:
                self.imagem = ImageTk.PhotoImage(img.resize((512,448),Image.Resampling.NEAREST))
            self.tela.create_image(0,0,image=self.imagem,anchor='nw')
            self.tela.create_rectangle(2*x-2,2*y-2,2*(x+n)+2,2*(y+n)+2,outline='#ffdf54',width=2)
        except OSError:
            self.tela.create_text(256,224,text='Captura indisponível',fill='white')
        if n in (8,16):
            self.peca = ImageTk.PhotoImage(sprite(r).resize((96,96),Image.Resampling.NEAREST))
            px,py = (450 if x<128 else 62),62
            self.tela.create_rectangle(px-53,py-53,px+53,py+53,fill='#223449',outline='#65e6cc')
            self.tela.create_image(px,py,image=self.peca)

if __name__=='__main__':
    janela = tk.Tk()
    Painel(janela)
    janela.mainloop()
