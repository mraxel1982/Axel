"""video.py nivel salida.mp4 : recorrido completo del nivel dibujado por el simulador (sin musica ni icono)."""
import os; RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
LV,OUT=sys.argv[1:3]; G=RAIZ + '/gdsim'; D=RAIZ + '/work/vid'; os.makedirs(D,exist_ok=True)
FPS=30; END=153.6; N=int(END*FPS); K=12; cut=[round(i*N/K) for i in range(K+1)]
def seg(i):
    a,b=cut[i],cut[i+1]; p=f'{D}/p{i:02d}.mp4'; ts=','.join('%.4f'%(j/FPS+.001) for j in range(a,b))
    s=subprocess.Popen(['./gdsim','--level',LV,'--times',ts,'--w','1280','--h','720'],cwd=G,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','31','-pix_fmt','yuv420p','-threads','1',p],stdin=s.stdout,check=True); s.stdout.close(); s.wait(); return p
with ThreadPoolExecutor(4) as ex: P=list(ex.map(seg,range(K)))
open(f'{D}/l.txt','w').write(''.join(f"file '{p}'\n" for p in P))
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{D}/l.txt','-c','copy','-movflags','+faststart',OUT],check=True)
print('listo',os.path.getsize(OUT)/1e6,'MB')
