from mapas import *
def extrair(im):
 ref=Image.new('RGBA',(768,768))
 for j,(x,y,w,h) in enumerate([(0,1040,352,160),(0,1616,352,96),(0,2032,352,160),(16,3088,320,144)]):
  ref.alpha_composite(im.crop((x,y,x+w,y+h)),(384*(j%2)+(384-w)//2,384*(j//2)+(384-h)//2))
 ref.save(root/'modulos.png')
if __name__=='__main__':extrair(Image.open(root/'estacao.png'))
