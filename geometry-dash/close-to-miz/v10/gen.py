"""gen.py salida.txt [escenas...]: construye la v10 (o solo algunas escenas, para pruebas)."""
import sys, time; sys.path.insert(0, '.')
from shot import *
import e_a, e_g
ALL = {2: e_a.s2, 3: e_a.s3, 4: e_a.s4, 5: e_a.s5}
try:
    import e_b; ALL.update({6: e_b.s6, 7: e_b.s7, 8: e_b.s8, 9: e_b.s9, 10: e_b.s10})
except ImportError: pass
try:
    import e_c; ALL.update({1: e_c.s1, 12: e_c.rec, 11: e_c.s11})
except ImportError: pass
out = sys.argv[1]; sel = [int(x) for x in sys.argv[2:]] or sorted(ALL); L = Level(); sh = Show(L); t = time.time()
for k in sel: ALL[k](sh)
if 1 in sel: e_c.cine(sh)
e_g.glob(sh); import e_s; print('camara', e_s.camera(sh), 'con margen', e_s.headroom(sh, [47, 61, 82, 147, 124, 159, 160, 173, 174, 185] + ([sh.helix] if hasattr(sh, 'helix') else []))); n = L.prune(); al = L.objs + L.new; print('escenas', sel, 'objetos', len(al), 'triggers', sum(o['1'] in TRIG for o in al), 'podados', n, 'canales', L._ch, 'grupos', L._gr, 'seg %.1f' % (time.time() - t)); L.save_txt(out)
