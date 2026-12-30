"""hoja.py nivel salida cols ancho t1,t2,...  : fotogramas concretos en una hoja"""
import os,subprocess,sys,numpy as np
from PIL import Image,ImageDraw
G=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/gdsim'; lv,out,cols,w,ts=sys.argv[1:6]; lv=os.path.abspath(lv); cols,w=int(cols),int(w); ts=[float(t) for t in ts.split(',')]; h=w*9//16
s=subprocess.run(['./gdsim','--level',lv,'--times',','.join(f'{t:.3f}' for t in sorted(ts))]+sys.argv[6:],capture_output=True,cwd=G).stdout
F=np.frombuffer(s,np.uint8).reshape(len(ts),720,1280,3); rows=-(-len(ts)//cols); im=Image.new('RGB',(cols*w,rows*h)); d=ImageDraw.Draw(im)
for i,t in enumerate(sorted(ts)):
    im.paste(Image.fromarray(F[i]).resize((w,h),Image.LANCZOS),((i%cols)*w,(i//cols)*h)); d.text(((i%cols)*w+4,(i//cols)*h+2),f'{t:.2f}',fill=(255,255,0))
im.save(out,quality=92)
