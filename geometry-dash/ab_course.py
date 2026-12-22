"""Constructor de recorridos: simula al jugador y pone el terreno alrededor de su trayectoria.

En vez de repartir bloques a ojo, cada sección se escribe como una coreografía: "salta en el beat
8, cae en una caja de 1 bloque, corre hasta el 10...". El constructor simula ese tramo con la física
del juego y coloca la plataforma justo donde cae el jugador, con espacio de sobra para llegar un
poco antes o un poco después. Así todo queda al ritmo y todo se puede pasar.
"""
from __future__ import annotations

import math

import ab_physics as ph
from ab_song import SONG, X, T, K, SPB, U, VEL, speed_at

C = 30.0
TOQUE = 3 if SONG == "close" else 6     # cuadros que dura un toque normal
k_of = K


def an(anim):
    return {"anim": anim} if anim else {}


class Course:
    def __init__(self):
        self.world = ph.World()
        self.p = ph.P(x=0.0)
        self.f = 0
        self.holds: dict[int, bool] = {}
        self.structs: list[dict] = []      # plataformas y terreno, para decorarlos
        self.clicks: list[tuple] = []      # (beat, cuadros que se mantiene, qué hace)
        self.flights: list[tuple] = []     # (beat ini, beat fin, guía)
        self.events: list[dict] = []       # cosas que se mueven, para los triggers
        self.modes: list[tuple] = [(0, "cube")]
        self.routes: list[dict] = []       # caminos alternos
        self.trace: list[tuple] = [(0.0, 15.0, "cube", 1)]
        self._sid = 0
        self.recording = True

    # ------------------------------------------------------------------ simulación
    def vf(self, k=None):
        """unidades por cuadro"""
        return VEL[speed_at(k if k is not None else K(self.p.x))] / 60

    def step(self):
        h = self.holds.get(self.f, False)
        q = ph.frame(self.p, h, self.world)
        if q.dead:
            raise RuntimeError(f"muere en beat {K(q.x):.2f} y={q.y:.0f}: {q.why}")
        self.p = q
        self.f += 1
        if self.recording:
            self.trace.append((q.x, q.y, q.mode, q.g))

    def to(self, k):
        f1 = ph.frame_at(T(k))
        while self.f < f1:
            self.step()
        if abs(self.p.x - X(k)) > 14:
            raise RuntimeError(f"desfasado en beat {k}: va {self.p.x - X(k):.0f} u, y={self.p.y:.0f} (¿portal de velocidad?)")
        return self

    def click(self, k, hold=None, what="salto"):
        self.to(k)
        hold = hold or TOQUE
        for i in range(hold):
            self.holds[self.f + i] = True
        self.clicks.append((k, hold, what))
        self.step()
        return self

    def predict(self, h=None, k=None, limit=400):
        """Sin tocar nada: dónde estará al pasar por la altura h (en bloques) o en el beat k."""
        p, f = self.p, self.f
        above = False
        for _ in range(limit):
            if k is not None and f >= ph.frame_at(T(k)):
                return p
            p = ph.frame(p, self.holds.get(f, False), self.world)
            f += 1
            if p.dead:
                raise RuntimeError(f"predicción muere en beat {K(p.x):.2f} y={p.y:.0f}: {p.why}")
            if h is not None:
                d = (p.y - p.half - h * C) if p.g > 0 else (h * C - p.y - p.half)
                above = above or d > 0
                if p.vy * p.g <= 0 and d <= 0.01:
                    if not above:
                        raise RuntimeError(f"no alcanza h={h}: tope {(p.y - p.half) / C:.2f} en beat {K(p.x):.2f}")
                    return p
        raise RuntimeError(f"no llega a h={h} (beat {K(self.p.x):.2f}, y={self.p.y:.0f})")

    # ------------------------------------------------------------------ piezas
    def item(self, oid, x, y, **kw):
        it = {"id": oid, "x": round(x, 2), "y": round(y, 2)}
        it.update(kw)
        return self.world.add(it)

    def struct(self, x0, n, top, depth=1, role="rock", anim=None, hang=False, solid_all=False, shift=0, **kw):
        """Bloque de n columnas; top = altura (en bloques) de la cara de arriba. hang: top es la
        cara de ABAJO de algo que cuelga y crece hacia arriba. Solo se ponen sólidas las celdas que
        se pueden tocar."""
        self._sid += 1
        s = {"id": self._sid, "x0": x0, "x1": x0 + C * n, "n": n, "top": top, "depth": depth,
             "role": role, "anim": anim, "hang": hang, "shift": shift}
        s.update(kw)
        self.structs.append(s)
        for i in range(n):
            for d in range(depth):
                if not solid_all and 0 < i < n - 1 and d > 0:
                    continue
                y = top * C + 15 + C * d if hang else top * C - 15 - C * d
                if y < 0:
                    continue
                self.item(ph.BLOCK, x0 + 15 + C * i, y + C * shift, sid=self._sid, **({"anim": anim} if anim else {}))
        return s

    def land(self, h, until, depth=1, role="rock", lead=6.0, tail=8.0, hang=None, canto=False, **kw):
        """Pone una plataforma donde cae el jugador; llega hasta el beat 'until' (+ margen)."""
        q = self.predict(h=h)
        v = self.vf()
        x0 = q.x - lead * v - 5
        fin = X(until) + tail * self.vf(until)
        if canto:                                            # con pico en la punta: 4 cuadros para tocar tarde más lo que tardas en librarlo
            fin = max(fin, X(until) + (10 if self.p.mode == "ball" else 8) * self.vf(until) + 36)
        n = max(2, int(math.ceil((fin - x0) / C)))
        s = self.struct(x0, n, h, depth=depth, role=role,
                        hang=(self.p.g < 0) if hang is None else hang, **kw)
        if canto:
            self.item(ph.SPIKE, s["x1"] - 15, h * C + (-15 if s["hang"] else 15) + C * s["shift"], canto=s["id"],
                      **an(s["anim"]), **({"flip": True} if s["hang"] else {}))
        return s

    def spikes(self, xa, xb, y=15.0, flip=False, small=False, **kw):
        """Fila de picos con centros de xa a xb."""
        n = max(1, int(round((xb - xa) / C)) + 1)
        out = []
        if small:                       # el pico chico va 6 arriba de la superficie
            y += 9 if flip else -9
        for i in range(n):
            x = xa + (xb - xa) * i / (n - 1) if n > 1 else (xa + xb) / 2
            out.append(self.item(ph.SMALL if small else ph.SPIKE, x, y, flip=flip, **kw))
        return out

    def under(self, k0, k1, n=None, y=None, frac=0.5, **kw):
        """n picos centrados debajo del salto que va de k0 a k1 (a la altura del piso y)."""
        xa, xb = X(k0), X(k1)
        c = xa + (xb - xa) * frac
        w = C * (n - 1) / 2
        return self.spikes(c - w, c + w, **({"y": y} if y is not None else {}), **kw)

    def canto(self, k, h):
        """Pico en la punta de la plataforma donde estás: hay que brincar, no dejarse caer caminando."""
        x1 = max(it["x"] for it in self.world.items if it["id"] == ph.BLOCK and abs(it["y"] - (h * C - 15)) < 1
                 and self.p.x - 30 < it["x"] < X(k) + 130) + 15
        s = next(s for s in self.structs if s["top"] == h and abs(s["x1"] - x1) < 2)
        self.item(ph.SPIKE, x1 - 15, h * C + 15, canto=s["id"])

    def hz(self, k0, k1, h=0, up=False, step=C, **kw):
        """Peligros sobre una superficie entre dos beats: h = altura de la superficie (bloques)."""
        y = h * C - 15 if up else h * C + 15
        xa, xb = X(k0), X(k1)
        n = max(1, int((xb - xa) // step))
        c, w = (xa + xb) / 2, step * (n - 1) / 2
        xs = [c - w + step * i for i in range(n)]
        busy = [it for it in self.world.items if it["id"] == ph.BLOCK and abs(it["y"] - y) < 29.9 and not it.get("anim")]
        if SONG != "close":                                  # donde ya hay plataforma no cabe un pico
            xs = [x for x in xs if not any(abs(it["x"] - x) < 32 for it in busy)]
        return [self.item(ph.SPIKE, x, y, flip=up, **kw) for x in xs]

    def guard(self, k0, k1, step=66.0, lo=66.0, hi=234.0, top=10):
        """Picos en el piso y en el techo donde la trayectoria ya volada pasa lejos: ahí hay que seguir tocando."""
        x = X(k0)
        while x < X(k1):
            a, b = self.ys(K(x - 70), K(x + 70))
            if a - self.p.half > lo - 15:
                self.hz(K(x - 15), K(x + 16))
            if b + self.p.half < hi + 15:
                self.hz(K(x - 15), K(x + 16), h=top, up=True)
            x += step

    def barn(self, k0, st, dk=0.45, small=True, **kw):
        """Pico (chico) sobre una plataforma que se mueve: se mueve con ella."""
        y = st["top"] * C + (6 if small else 15) + C * st.get("shift", 0)
        return self.item(ph.SMALL if small else ph.SPIKE, X(k0 + dk), y, **an(st["anim"]), on=st["id"], **kw)

    def orb(self, k, kind="yellow", hold=5, ahead=0, **kw):
        """Orbe en el punto donde estará el jugador en el beat k, y el clic para usarlo."""
        self.to(k)
        fall = -self.p.vy * self.p.g    # cayendo rápido: el orbe va un poco adelante, para que haya
        n = (2 if fall > 9 else 1 if fall > 5 else 0) + ahead    # el mismo margen antes y después
        q = self.predict(k=K(self.p.x + n * self.vf())) if n else self.p
        self.item(ph.ORB_ID[kind], q.x + 4, q.y, **kw)
        return self.click(k, hold=hold, what=kind)

    def pad(self, k, kind="yellow", h=0, flip=False):
        """Pad en el piso (altura h) que se pisa en el beat k."""
        w = ph.BOX[ph.PAD_ID[kind]][0]
        y = h * C + (-3 if flip else 3)
        self.item(ph.PAD_ID[kind], X(k) + self.p.half + w / 2, y, flip=flip)
        self.to(k + 0.06)
        return self

    def _py(self, k, y, cap=178.0):
        """Altura del portal: la que se pida, o justo donde va a pasar el jugador."""
        if y is None:
            y = round(self.predict(k=k).y / 5) * 5
        return min(cap, max(45.0, y))

    def portal(self, k, mode, y=None):
        self.item(ph.MODE_ID[mode], X(k) + 32, self._py(k, y, 145.0 if mode in ("ball", "spider") else
                                                       178.0 if mode in ph.ZONE else 260.0))
        self.modes.append((k, mode))

    def speed(self, k, v, y=None):
        self.item(ph.SPEED_ID[v], X(k) + 15 + ph.BOX[ph.SPEED_ID[v]][0] / 2, self._py(k, y, 260.0))

    def size(self, k, mini, y=None):
        self.item(ph.MINI_SIZE if mini else ph.NORMAL_SIZE, X(k) + 15.5 + 15, self._py(k, y, 260.0))

    def grav(self, k, up, y=45.0):
        self.item(ph.GRAV_UP if up else ph.GRAV_DOWN, X(k) + 27, y)

    def coin(self, n, x, y, **kw):
        self.item(ph.COIN, x, y, coin=n, **kw)

    def missed(self):
        """Portales, velocidades y pads por los que el jugador pasó sin tocarlos."""
        must = set(ph.PORTALS) | set(ph.SPEED_IDS) | {ph.MINI_SIZE, ph.NORMAL_SIZE, ph.GRAV_UP, ph.GRAV_DOWN}
        return [(round(K(it["x"]), 2), it["id"], it["y"]) for i, it in enumerate(self.world.items)
                if it["id"] in must and not it.get("oculto") and it["x"] < self.p.x - 60 and i not in self.p.used]

    # ------------------------------------------------------------------ alrededor de lo ya volado
    def ys(self, k0, k1):
        """Altura mínima y máxima (centro del jugador) entre dos beats ya simulados."""
        xa, xb = X(k0), X(k1)
        v = [y for x, y, _, _ in self.trace if xa <= x <= xb]
        return min(v), max(v)

    def pillar(self, k, n=1, below=None, above=None, top=10, role="pillar", dk=0.0, tip=True, anim_lo=None,
               anim_hi=None):
        """Columnas en el beat k con hueco: 'below' y 'above' son el espacio libre (unidades) entre el
        jugador y la columna de abajo / de arriba. tip: remata la punta con un pico."""
        x0 = X(k) - C * n / 2 + dk
        w = 20 + self.p.half
        lo, hi = self.ys(k_of(x0 - w), k_of(x0 + C * n + w))
        out = []
        if below is not None:
            h = (lo - self.p.half - below) / C
            h = int(math.floor(h - (1 if tip else 0)))
            if h > 0:
                out.append(self._terrain(x0, n, h, h, h, role, False, anim_lo))
            if tip and h >= 0:
                self.spikes(x0 + 15, x0 + C * n - 15, y=h * C + 15, role=role, **an(anim_lo))
        if above is not None:
            h = (hi + self.p.half + above) / C
            h = int(math.ceil(h + (1 if tip else 0)))
            if h < top:
                out.append(self._terrain(x0, n, h, top - h, top - h, role, True, anim_hi))
            if tip and h <= top:
                self.spikes(x0 + 15, x0 + C * n - 15, y=h * C - 15, flip=True, role=role, **an(anim_hi))
        return out

    def jelly(self, k, kind="yellow", role="jelly", wide=0, **kw):
        """Medusa: un pad flotando justo donde cae el jugador en el beat k."""
        self.to(k - 0.35 * U)
        q = self.predict(k=k)
        w, h = ph.BOX[ph.PAD_ID[kind]]
        for dx in [-25 + 26 * j for j in range(3 + wide)]:         # tres pads juntos: la medusa entera rebota, no solo el centro
            self.item(ph.PAD_ID[kind], q.x + dx, q.y - q.half - h / 2 + 2, role=role)
        self._sid += 1
        self.structs.append({"id": self._sid, "x0": q.x - 40, "x1": q.x + 44 + 26 * wide, "n": 0, "role": role,
                             "top": (q.y - q.half) / C, "pad": kind, "k": k, "depth": 0, "anim": None,
                             "hang": False, **kw})
        self.to(k + 0.08)
        return self

    def tele(self, k, h, until, role="crystal", depth=1, hold=2, tope=False, **kw):
        """Araña: en el beat k salta de golpe a una repisa cuya cara está a la altura h."""
        self.to(k)
        v = self.vf()
        hang = self.p.g > 0
        x0 = self.p.x - 7 * v - 15
        n = int(math.ceil((X(until) + 7 * v + 15 - x0) / C)) 
        s = self.struct(x0, n, h, depth=depth, role=role, hang=hang, **kw)
        if tope:                                             # pico en la punta: no se vale quedarse deslizando
            self.item(ph.SPIKE, s["x1"] - 15, h * C + (-15 if hang else 15), flip=hang)
        self.click(k, hold, "araña")
        return s

    def taps(self, ks, k1, hold=2):
        for k in ks:
            self.click(k, hold, "toque")
        return self.to(k1)

    def wave(self, turns, k1):
        """Ola: cambia de dirección en cada beat de 'turns' (empieza bajando)."""
        up = False
        for i, k in enumerate(turns):
            up = not up
            if up:
                k2 = turns[i + 1] if i + 1 < len(turns) else k1
                f0, f1 = ph.frame_at(T(k)), ph.frame_at(T(k2))
                for f in range(f0, f1):
                    self.holds[f] = True
                self.clicks.append((k, f1 - f0, "ola"))
        return self.to(k1)

    def follow(self, k0, k1, gap, role="cave", quant=2, **kw):
        """Cueva alrededor de la trayectoria ya simulada: gap = [(beat, espacio)]."""
        ks, k = [], k0 - 0.3 * U
        while k <= k1 + 0.3 * U:
            ks.append((k, sum(self.ys(k - 0.02 * U, k + 0.02 * U)) / 2))
            k += 0.06 * U
        return self.cave(k0, k1, ks, gap, role=role, quant=quant, **kw)

    # ------------------------------------------------------------------ terreno para volar
    def cave(self, k0, k1, path, gap, role="cave", quant=3, floor=True, ceil=True, top=10, skip=(), thin=2):
        """Terreno pegado al piso y al techo REALES del juego que deja libre path(k) +- gap(k).
        quant: ancho (en columnas) de cada escalón de roca, para que no se vea dentado."""
        x, x1 = X(k0), X(k1)
        fp, gp = ph.curve([(X(k), y) for k, y in path]), ph.curve([(X(k), g) for k, g in gap])
        lo_h, hi_h = [], []
        xs = []
        while x < x1:
            pts = [x + C * quant * j / 6 for j in range(7)]
            lo_h.append(max(0, int(math.floor(min(fp(a) - gp(a) for a in pts) / C))))
            hi_h.append(min(top, int(math.ceil(max(fp(a) + gp(a) for a in pts) / C))))
            xs.append(x)
            x += C * quant
        for hs, hang, use in ((lo_h, False, floor), (hi_h, True, ceil)):
            if not use:
                continue
            i = 0
            while i < len(xs):          # junta columnas de la misma altura
                j = i
                while j + 1 < len(xs) and hs[j + 1] == hs[i]:
                    j += 1
                h = hs[i]
                solid = h >= thin if not hang else h <= top - thin   # sin techitos planos de 1 bloque
                kmid = K((xs[i] + xs[j]) / 2)
                if solid and not any(a <= kmid <= b for a, b in skip):
                    prev = hs[i - 1] if i else h
                    nxt = hs[j + 1] if j + 1 < len(xs) else h
                    dep = h if not hang else top - h
                    need = max(1, (h - min(prev, nxt)) if not hang else (max(prev, nxt) - h))
                    self._terrain(xs[i], (j - i + 1) * quant, h, dep, need, role, hang)
                i = j + 1
        return fp

    def _terrain(self, x0, n, h, depth, need, role, hang, anim=None):
        self._sid += 1
        st = {"id": self._sid, "x0": x0, "x1": x0 + C * n, "n": n, "top": h, "depth": depth,
              "role": role, "anim": anim, "hang": hang, "terrain": True}
        self.structs.append(st)
        for i in range(n):
            for d in range(depth):
                if d >= (need + 1 if i in (0, n - 1) else 1):
                    continue
                y = h * C + 15 + C * d if hang else h * C - 15 - C * d
                self.item(ph.BLOCK, x0 + 15 + C * i, y, sid=self._sid, **an(anim))
        return st

    def fly(self, k1, guide, margins=(9, 7, 5, 3), width=60):
        """Resuelve el vuelo hasta el beat k1 siguiendo la guía [(beat, y)], con margen extra
        alrededor de todo lo que mata."""
        k0 = K(self.p.x)
        fn = ph.curve([(X(k), y) for k, y in guide])
        n = ph.frame_at(T(k1)) - self.f
        for m in margins:
            w = ph.World(self.world.items, inflate=m)
            path, last = ph.beam(w, self.p, n, fn, width=width)
            if path is not None:
                break
        else:
            raise RuntimeError(f"vuelo {k0:.1f}-{k1}: se atora en beat {K(last.x):.2f} y={last.y:.0f}")
        prev = self.p.hold
        for i, h in enumerate(path):
            if h:
                self.holds[self.f + i] = True
            else:
                self.holds.pop(self.f + i, None)
        self.flights.append((k0, k1, m, guide))
        for _ in range(n):
            self.step()
        return self

    def pilot(self, plan, k1, width=10, vend=0.0, yend=None, min_hold=3, inflate=8):
        """Nave: APRIETA exactamente en cada golpe de 'plan' = [(beat, altura en ese beat)] y busca
        cuándo soltar para llegar al siguiente golpe a la altura pedida. Así cada toque va con la música."""
        w = ph.World(self.world.items, inflate=inflate)
        self.to(plan[0][0])
        beam = [(0.0, self.p, [])]
        f0 = self.f
        stops = [(ph.frame_at(T(k)), y) for k, y in plan] + [(ph.frame_at(T(k1)), None)]
        for (fa, _), (fb, yb) in zip(stops, stops[1:]):
            n, cand = fb - fa, []
            for sc, p, holds in beam:
                q = p
                for r in range(1, n - 2):                       # q: apretado r cuadros; de ahí se suelta
                    q = ph.frame(q, True, w)
                    if q.dead:
                        break
                    if r < min_hold:
                        continue
                    z = q
                    for _ in range(n - r):
                        z = ph.frame(z, False, w)
                        if z.dead:
                            break
                    if z.dead:
                        continue
                    e = abs(z.y - yb) + 5.0 * max(0.0, abs(z.vy + 2.2) - 2.0) if yb is not None else 6.0 * abs(z.vy - vend) + (0 if yend is None else abs(z.y - yend))
                    cand.append((sc + e, z, holds + [(fa, fa + r)]))
            if not cand:
                raise RuntimeError(f"nave: se atora entre {K(beam[0][1].x):.1f} y el siguiente golpe (y={beam[0][1].y:.0f})")
            cand.sort(key=lambda t: t[0])
            keep, seen = [], set()
            for t in cand:
                key = (round(t[1].y / 4), round(t[1].vy))
                if key not in seen:
                    seen.add(key)
                    keep.append(t)
                if len(keep) >= width:
                    break
            beam = keep
        for (fa, fr), (k, _) in zip(beam[0][2], plan):
            for f in range(fa, fr):
                self.holds[f] = True
            self.clicks.append((k, fr - fa, "nave"))
        self.flights.append((plan[0][0], k1, inflate, plan))
        while self.f < f0 + sum(b[0] - a[0] for a, b in zip(stops, stops[1:])):
            self.step()
        return self

    def turns(self, k0, k1, tol=6.0):
        """Puntos donde la trayectoria ya volada cambia de sentido: [(beat, y, +1 arriba / -1 abajo)]."""
        pts = [(x, y) for x, y, _, _ in self.trace if X(k0) <= x <= X(k1)]
        out, d, ext = [], 0, pts[0]
        for x, y in pts:
            if d >= 0 and y > ext[1] or d <= 0 and y < ext[1]:
                if d == 0:
                    d = 1 if y > ext[1] else -1
                ext = (x, y)
            elif abs(y - ext[1]) > tol:
                out.append((K(ext[0]), ext[1], d))
                d, ext = -d, (x, y)
        return out

    # ------------------------------------------------------------------ caminos alternos
    def fork(self, name):
        """Guarda el estado para construir un camino alterno desde aquí."""
        return {"name": name, "p": self.p.clone(), "f": self.f, "holds": dict(self.holds),
                "nclicks": len(self.clicks)}

    def branch(self, saved, build, join):
        """Construye el camino alterno 'build(self)' desde un fork y vuelve al principal. En el beat
        'join' ya debe ir igual que el camino principal."""
        keep = (self.p, self.f, self.holds, list(self.clicks))
        self.p, self.f, self.holds = saved["p"], saved["f"], dict(saved["holds"])
        self.clicks = []
        self.recording = False
        build(self)
        self.to(join)
        self.routes.append({"name": saved["name"], "p0": saved["p"].clone(), "f0": saved["f"], "f1": self.f, "join": join,
                            "holds": {f for f in self.holds if saved["f"] <= f < self.f},
                            "end": (round(self.p.y, 1), self.p.mode, self.p.g), "coins": self.p.coins,
                            "clicks": self.clicks})
        self.p, self.f, self.holds, self.clicks = keep
        self.recording = True


def draw(c, k0, k1, path, scale=0.5):
    """Mapa simple del recorrido (para revisar el diseño sin decoración)."""
    from PIL import Image, ImageDraw
    x0, x1 = X(k0), X(k1)
    row = 1900.0
    rows = int(math.ceil((x1 - x0) / row))
    H = 420
    img = Image.new("RGB", (int(row * scale), int(rows * H * scale)), (16, 18, 30))
    d = ImageDraw.Draw(img)

    def pt(x, y):
        r = int((x - x0) // row)
        return ((x - x0 - r * row) * scale, ((r + 1) * H - 30 - y) * scale)
    for r in range(rows):
        d.line([(0, ((r + 1) * H - 30) * scale), (row * scale, ((r + 1) * H - 30) * scale)], fill=(90, 90, 110))
    k = math.ceil(k0)
    while k <= k1:
        a = pt(X(k), 0)
        d.line([a, (a[0], a[1] - 390 * scale)], fill=(40, 44, 60))
        d.text((a[0] + 2, a[1] + 2), str(k), fill=(150, 150, 170))
        k += 1
    col = {ph.BLOCK: (70, 130, 190), ph.SPIKE: (230, 80, 80), ph.SMALL: (230, 120, 80), ph.COIN: (255, 220, 60)}
    for it in c.world.items:
        if not x0 <= it["x"] <= x1:
            continue
        w, h = ph.BOX[it["id"]]
        dx = dy = 0
        if it.get("anim"):
            dx, dy = ph.offset(it, T(K(it["x"])), ())
        if it["id"] in (ph.SPIKE, ph.SMALL):
            s = -1 if it.get("flip") else 1
            hh = 15 if it["id"] == ph.SPIKE else 7
            if pt(it["x"] - 14 + dx, 0)[0] > pt(it["x"] + 14 + dx, 0)[0]:
                continue
            d.polygon([pt(it["x"] - 14 + dx, it["y"] - hh * s + dy), pt(it["x"] + 14 + dx, it["y"] - hh * s + dy),
                       pt(it["x"] + dx, it["y"] + hh * s + dy)], fill=col[it["id"]])
            continue
        a, b = pt(it["x"] - w / 2 + dx, it["y"] + h / 2 + dy), pt(it["x"] + w / 2 + dx, it["y"] - h / 2 + dy)
        if b[0] < a[0]:
            continue
        f = col.get(it["id"], (90, 220, 120) if it["id"] in ph.PORTALS else (240, 200, 90))
        if it["id"] in ph.ORBS:
            d.ellipse([a, b], outline={"pink": (255, 120, 220), "blue": (90, 160, 255), "green": (90, 255, 120),
                                       "red": (255, 80, 80), "black": (200, 200, 200), "dash": (0, 255, 200)}.get(
                ph.ORBS[it["id"]], (255, 230, 80)), width=2)
        else:
            d.rectangle([a, b], fill=f if it["id"] == ph.BLOCK else None, outline=(140, 200, 240) if it.get("anim") else f)
    for x, y, m, g in c.trace[::2]:
        if x0 <= x < x1:
            a = pt(x, y)
            d.point(a, fill=(150, 255, 120))
            d.point((a[0], a[1] + 1), fill=(150, 255, 120))
    for k, h, what in c.clicks:
        if k0 <= k <= k1:
            y = min(c.trace, key=lambda t: abs(t[0] - X(k)))[1]
            a = pt(X(k), y)
            d.ellipse([a[0] - 3, a[1] - 3, a[0] + 3, a[1] + 3], fill=(255, 255, 255))
    img.save(path)
    return img.size


# ====================================================================== piezas que se mueven
def mv(k, beats, dx, dy, how="io", ev=None):
    """Un movimiento: empieza en el beat k y dura 'beats'. Con ev, el beat cuenta desde que se
    activa el orbe 'ev'."""
    return (T(k) if ev is None else k * SPB, beats * SPB, dx, dy, how, ev)
