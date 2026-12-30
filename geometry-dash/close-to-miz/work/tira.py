"""tira.py video salida.jpg ancho n t1,t2,... : por cada t, n cuadros seguidos del video (fila)."""
import subprocess,sys
from PIL import Image,ImageDraw
V,OUT,w,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); T=[float(x) for x in sys.argv[5].split(',')]; h=w*9//16; S=Image.new('RGB',(w*n,h*len(T))); d=ImageDraw.Draw(S)
for j,t in enumerate(T):
    t0=t-(n//2)/30; p=subprocess.run(['ffmpeg','-loglevel','error','-ss','%.4f'%(t0+.005),'-i',V,'-frames:v',str(n),'-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    for i in range(min(n,len(p)//(w*h*3))): S.paste(Image.frombytes('RGB',(w,h),p[i*w*h*3:(i+1)*w*h*3]),(i*w,j*h)); d.text((i*w+4,j*h+3),'%.2f'%(t0+i/30),fill=(255,255,0))
S.save(OUT,quality=90); print(S.size)
