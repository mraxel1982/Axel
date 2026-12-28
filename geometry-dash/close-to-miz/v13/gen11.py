"""gen11.py salida.txt : construye el nivel entero a partir de la version 9 (musica ajustada a la cancion real). Con QUIEN=archivo guarda quien pidio cada grupo y con AUTOR=archivo que funcion dibujo cada pieza."""
import sys, time; sys.path.insert(0, '.')
from shot import *
import n1, n2, n3, n4, n5, n6, previa, cinema, n8, n10, n11, e_c, e_g, e_s, global11
def build(partes=None):
    L = Level(); sh = Show(L); t = time.time()
    L.apunta = {} if os.environ.get('QUIEN') else None
    L.autor = {} if os.environ.get('AUTOR') else None
    # el orden importa: los recuerdos vuelven a ensenar la avenida, el concierto, la pareja y la salida, asi que van despues de ellas
    for nm, fn in (('S1', n1.s1), ('S2', n2.s2), ('S3', n3.s3), ('S4', n4.s4), ('S5', n5.s5a), ('S5b', n5.s5b), ('S6', n6.s6), ('previa', previa.previa), ('S7', cinema.s7), ('S8-9', n8.s89), ('S10', n10.s10), ('recuerdos', n10.rec), ('S11', n11.s11)):
        a = len(L.new); t1 = time.time(); fn(sh); print(f"{nm:10} objetos nuevos {sum(o['1'] not in TRIG for o in L.new[a:])} triggers {sum(o['1'] in TRIG for o in L.new[a:])} seg {time.time() - t1:.1f}")
    if L.apunta: import json; json.dump(L.apunta, open(os.environ['QUIEN'], 'w'))
    global11.todo(sh); n = L.prune(); al = L.objs + L.new
    if L.autor: open(os.environ['AUTOR'], 'w').write('\n'.join(L.autor.get(id(o), (0, '?'))[1] for o in al))
    print('TOTAL objetos', len(al), 'triggers', sum(o['1'] in TRIG for o in al), 'podados', n, 'canales', L._ch, 'grupos', L._gr, 'seg %.1f' % (time.time() - t)); return L
if __name__ == '__main__': build().save_txt(sys.argv[1])
