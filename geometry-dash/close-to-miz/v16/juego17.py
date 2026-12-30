"""juego17.py: lo que se juega. Cada cosa pone su dibujo (piezas de una capa ya convertida) y su golpe de verdad (objetos escondidos), y lo apunta en el Mundo del robot que comprueba el camino."""
from e17 import *
from fis17 import *
class Juego:
    def __init__(s, lu, M, zl=3, z=-300):
        s.lu, s.L, s.T, s.M = lu, lu.L, lu.T, M; s.p = Plano(lu, 1., zl, z); s.p.x0 = s.p.y0 = s.p.cm = 0.; s.p.la = Lay(s.L, (0, 0), s.p.gr, zl=zl, ch=lu.ch); s.n = 0
    def obj(s, i, x, y, esconde=True, **k):
        """objeto que choca o se toca (sin grupo: siempre esta)."""
        o = {'1': str(i), '2': num(round(x, 2)), '3': num(round(y, 2))}
        if esconde: o['135'] = '1'
        o.update({a.lstrip('k'): num(v) for a, v in k.items()}); s.L.new.append(o); s.n += 1; return o
    def trozos(s, i, x0, x1, y0, y1, w, h, **k):
        """una pieza que choca, en trozos de 120 como mucho: el juego solo revisa las piezas con el centro en las casillas (100x100) vecinas del jugador. El primer trozo va en su lugar y los demas al final, para no mover los indices de la poda."""
        nx, ny = max(1, math.ceil((x1 - x0) / 120)), max(1, math.ceil((y1 - y0) / 120)); a, b = (x1 - x0) / nx, (y1 - y0) / ny; R = []
        for q in range(nx * ny):
            y = y0 + (q // nx + .5) * b; o = s.obj(i, x0 + (q % nx + .5) * a, y, k128=round(a / w, 4), k129=round(b / h, 4), **{e: v(y) if callable(v) else v for e, v in k.items()}); R.append(o)
            if q: s.L.new.pop(); s.L.__dict__.setdefault('resto', []).append(o)
        return R
    def solido(s, x0, x1, y0, y1): s.trozos(1, x0, x1, y0, y1, 30, 30); s.M.S.append((x0, x1, y0, y1))
    def mortal(s, x0, x1, y0, y1): s.trozos(8, x0, x1, y0, y1, 6, 12); s.M.M.append((x0, x1, y0, y1))
    def orbe(s, x, y, t='36', g=None): s.M.O.append((x, y, str(t), 1)); return s.obj(t, x, y, g is None, **({'k57': g} if g else {}))
    def pad(s, x, y, t='35', rot=0): s.M.P.append((x, y + 2.5, str(t), 1)); return s.obj(t, x, y + 2.5, True, **({'k6': rot} if rot else {}))
    def modo(s, x, modo=None, g=None, y=None, alto=12):
        """portal escondido, tan alto que siempre se toca."""
        y = s.lu.cy if y is None else y
        if modo: s.trozos({'cubo': 12, 'nave': 13, 'onda': 660}[modo], x - 17, x + 17, y - 43 * alto, y + 43 * alto, 34, 86, k111=1, k511=1, k64=1, k67=1)
        if g: s.trozos(10 if g > 0 else 11, x - 12.5, x + 12.5, y - 37.5 * alto, y + 37.5 * alto, 25, 75, k64=1, k67=1)
        s.M.C.append((x, modo, g))
    def salto_y(s, x, y, alto=9):
        """teletransporte escondido: el jugador queda en la altura y (la salida, clave 54, se cuenta desde el centro de cada trozo)."""
        h = 37.5 * alto; m = min(150, h); s.obj(747, x, y, k128=1, k129=round(m / 37.5, 4), k54=0, k64=1, k67=1); s.M.T.append((x, y))      # el de en medio no necesita la clave 54; los de arriba y abajo quedan separados para no tocar dos a la vez
        for u, v in ((y + 185, y + h), (y - h, y - 185)):
            if v - u > 40: s.L.__dict__.setdefault('resto', []).append(s.trozos(747, x - 12.5, x + 12.5, u, v, 25, 75, k54=lambda c: round(y - c, 2), k64=1, k67=1)[0]); s.L.new.pop()
    def pinta(s, n, x, y, z=None, **k): return s.p.imagen(n, x, y, z=z, ancho=0, **k)
    def cosa(s, n, x, suelo, z=None, **k):
        """pone una cosa de utileria con los pies en `suelo`: su imagen se rindio con el piso `abajo` unidades sobre la orilla de abajo."""
        M = piezas(n)[2]; h = M['h'] / M['px']; ab = M.get('abajo', 5); return s.pinta(n, x, suelo + h / 2 - ab, z, **k)
class Saltos:
    """hace cuentas de saltos para poner las cosas donde toca."""
    def __init__(s, L): s.L = L
    @staticmethod
    def dura(dy=0., v=VJ): return (v + math.sqrt(max(0, v * v - 2 * G * dy))) / G
    @staticmethod
    def alto(t, v=VJ): return v * t - G * t * t / 2
    @staticmethod
    def cae(h): return math.sqrt(2 * h / G)
    # ---- en tiempos de la cancion
def llega(L, b, dy=0., v=VJ, dt=0.):
    """x donde cae el que salta en el tiempo b y termina dy mas arriba."""
    return L.x(.013 + b * BEAT + dt + Saltos.dura(dy, v))
def doble(L, b, b2, dy=0., t2='36', dy0=0.):
    """salta en b, toca un orbe en b2 y cae dy mas arriba: (x, alto) del orbe y x donde cae."""
    t = (b2 - b) * BEAT; h = Saltos.alto(t); v = ORBE[t2]; return (L.x(.013 + b2 * BEAT), h), L.x(.013 + b2 * BEAT + Saltos.dura(dy - h, v))
