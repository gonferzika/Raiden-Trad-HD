from pathlib import Path
import csv,json,subprocess
from PIL import Image
d=Path('Graficos')
def read(name):
 with (d/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=';'))
def verify(path,size):
 with Image.open(path) as im:
  assert im.size==size,path
  im.verify()
for group in ['objetos','blocos']:
 for row in read(group):
  verify(d/group/(row['id']+'.png'),(int(row['tamanho']),)*2)
for row in read('capturas'):
 tag=row['cena']
 data=json.loads((d/'dados'/(tag+'.json')).read_text())
 for name,layer in data['mapas'].items():
  verify(d/'mapas'/(tag+'_'+name+'.png'),(layer['colunas']*8,layer['linhas']*8))
 verify(d/'cenas'/(tag+'_OBJ.png'),(256,224))
for line in Path('HD/pack/lista.txt').read_text().splitlines():
 group,key=line.split()
 with Image.open(d/group/(key+'.png')) as im:
  verify(Path('HD/pack')/(key+'.png'),tuple(x*4 for x in im.size))
html=(d/'Galeria.html').read_text(encoding='utf8')
subprocess.run(['node','--check','-'],input=html.split('<script>')[1].split('</script>')[0].encode(),check=True)
print('PNG, metadados e sintaxe da galeria OK')
