"""reja.py nombre x0 y0 x1 y1 escala salida : recorte con cuadricula cada 50 px para sacar coordenadas (aclara un poco las sombras)"""
import sys; from geo import *
from PIL import ImageDraw
n,x0,y0,x1,y1,k,out=sys.argv[1],*map(int,sys.argv[2:6]),float(sys.argv[6]),sys.argv[7]
I=abre('../../entrada/ref/'+n+'/000.png')[y0:y1,x0:x1]**.62; im=Image.fromarray((I*255).astype(np.uint8)).resize((int((x1-x0)*k),int((y1-y0)*k)),3); d=ImageDraw.Draw(im,'RGBA')
for x in range((x0+49)//50*50,x1,50): d.line([((x-x0)*k,0),((x-x0)*k,im.height)],fill=(0,255,255,150 if x%100==0 else 60)); x%100==0 and d.text(((x-x0)*k+2,1),str(x),fill=(255,255,0))
for y in range((y0+49)//50*50,y1,50): d.line([(0,(y-y0)*k),(im.width,(y-y0)*k)],fill=(0,255,255,150 if y%100==0 else 60)); y%100==0 and d.text((2,(y-y0)*k+1),str(y),fill=(255,255,0))
im.save(out)
