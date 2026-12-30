import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
import palette
from prim import Trig
def build(only=None):
    L = Level(); palette.recolor(L); T = Trig(L)
    for m in (only or ['s1', 's2', 's3', 's4', 's5', 's6', 's7', 's8', 's10', 'rec', 's11', 'flash', 'sync', 'fix']):
        M = importlib.import_module(m); M.patch(L); M.build(L, T)
    return L
if __name__ == '__main__':
    L = build(sys.argv[2].split(',') if len(sys.argv) > 2 else None)
    L.save_txt(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'v9.txt'))
    print('objetos', len(L.objs) + len(L.new), 'nuevos', len(L.new))
