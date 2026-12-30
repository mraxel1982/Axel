"""mapa.py nivel salida.png t0 t1 : dibuja donde quedan los triggers en el editor."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/v10')
from core import *
import base64
from PIL import Image,ImageDraw,ImageFont
L=Level(sys.argv[1]); x0,x1=L.x(float(sys.argv[3])),L.x(float(sys.argv[4])); K=float(sys.argv[5]) if len(sys.argv)>5 else .5
T=[o for o in L.objs if (o['1'] in TRIG or 2904<=int(o['1'])<=2925) and x0-400<f(o,2)<x1]; ym=max(f(o,3) for o in L.objs)+60
W,H=int((x1-x0)*K),int((ym+200)*K); im=Image.new('RGB',(W,H),(30,32,44)); d=ImageDraw.Draw(im); ft=ImageFont.load_default(size=int(26*K))
C={'1913':(255,170,60),'2015':(255,170,60),'1520':(255,170,60),'1268':(240,240,240),'899':(255,90,90),'1006':(255,120,200),'1007':(120,220,255),'1049':(120,255,120),'901':(90,140,255),'1347':(90,200,255),'1346':(200,120,255),'2067':(160,90,255),'2903':(255,230,90)}
for o in L.objs:
    x,y=(f(o,2)-x0)*K,H-(f(o,3)+100)*K
    if not -50<x<W+50: continue
    if o['1']=='914': s=base64.urlsafe_b64decode(o['31']).decode(); k=f(o,128,1); d.text((x,y),s,fill=(255,255,255),anchor='mm',font=ImageFont.load_default(size=max(7,int(30*k*K))))
    elif o in T: pass
    elif f(o,3)>-60 and o['1'] in ('1','211','8'): d.rectangle((x-1,y-1,x+1,y+1),fill=(70,76,100))
for o in T: x,y=(f(o,2)-x0)*K,H-(f(o,3)+100)*K; r=12*K; d.ellipse((x-r,y-r,x+r,y+r),fill=C.get(o['1'],(150,150,150)))
im.save(sys.argv[2]); print(im.size)
