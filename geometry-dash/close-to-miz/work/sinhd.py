"""sinhd.py NIVEL SALIDA: el nivel como lo crea el juego con el modo de poco detalle encendido (sin las piezas con 103)."""
import sys
t=open(sys.argv[1]).read().split(';'); n=len(t); q=[t[0]]+[o for o in t[1:] if o and ',103,1,' not in ','+o+',']; open(sys.argv[2],'w').write(';'.join(q)+';'); print('piezas',n-1,'->',len(q)-1)
