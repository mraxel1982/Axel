"""b3.py: biblioteca para armar lugares en 3D (Blender) y sacarlos por capas con alfa. x derecha, y hacia el fondo, z arriba, en metros.
Todo lo que se dibuja va a la capa actual (S.capa); al rendir una capa lo demas no se ve pero sigue dando luz, sombra y reflejo."""
import bpy, math, random, sys, os, time
import numpy as np
from mathutils import Vector
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'r')
os.makedirs(OUT, exist_ok=True)
class Esc:
    def __init__(s, semilla=1):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = bpy.context.scene; s.mats = {}; s.lotes = {}; s.capa = 'a'; s.obs = {}; s.rnd = random.Random(semilla); s.luces = []
    # ---- materiales
    def mat(s, n, c=(.5, .5, .5), r=.6, m=0., e=None, ef=1., tex=None, k=1., k2=None, bump=0., trans=0., ior=1.45, alpha=1., esc=1., coat=0.):
        """tex: None|'ruido'|'ladrillo'|'agua'|'metal'|'madera'|'concreto'. k: cuanto varia el color. esc: tamano de la textura."""
        if n in s.mats: return n
        M = bpy.data.materials.new(n); M.use_nodes = True; N, K = M.node_tree.nodes, M.node_tree.links; b = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); I = b.inputs
        I['Base Color'].default_value = (*c, 1); I['Roughness'].default_value = r; I['Metallic'].default_value = m; I['IOR'].default_value = ior
        if trans: I['Transmission Weight'].default_value = trans
        if coat: I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .05
        if alpha < 1: I['Alpha'].default_value = alpha
        if e is not None: I['Emission Color'].default_value = (*e, 1); I['Emission Strength'].default_value = ef
        if tex:
            tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (esc,) * 3; K.new(tc.outputs['Object'], mp.inputs['Vector']); vec = mp.outputs['Vector']
            def ruido(e_, d=4, rug=.55): t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = e_; t.inputs['Detail'].default_value = d; t.inputs['Roughness'].default_value = rug; K.new(vec, t.inputs['Vector']); return t.outputs['Fac'] if 'Fac' in t.outputs else t.outputs[0]
            def rampa(f, a, b_, p0=.35, p1=.65): q = N.new('ShaderNodeValToRGB'); q.color_ramp.elements[0].position = p0; q.color_ramp.elements[1].position = p1; q.color_ramp.elements[0].color = (*a, 1); q.color_ramp.elements[1].color = (*b_, 1); K.new(f, q.inputs['Fac']); return q.outputs['Color']
            alto = None; dk = tuple(v * (1 - .55 * k) for v in c); lt = tuple(min(1, v * (1 + .45 * k)) for v in c)
            if tex in ('ruido', 'concreto', 'metal'):
                f = ruido(1.3, 6, .62); col = rampa(f, dk, lt, .36, .66)
                if tex == 'concreto': g = ruido(14, 3, .6); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = .45; K.new(col, mx.inputs[6]); K.new(rampa(g, (.55,) * 3, (1.0,) * 3, .35, .6), mx.inputs[7]); col = mx.outputs[2]; alto = g
                else: alto = f
                K.new(col, I['Base Color'])
                if tex == 'metal': K.new(rampa(f, (r * .7,) * 3, (min(1, r * 1.5),) * 3), I['Roughness'])
            if tex == 'ladrillo':
                br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.; br.inputs['Brick Width'].default_value = .46; br.inputs['Row Height'].default_value = .19; br.inputs['Mortar Size'].default_value = .016; br.inputs['Mortar Smooth'].default_value = .3
                # el muro mira a -y: ladrillos en (x, z); los costados usan (y, z)
                sep = N.new('ShaderNodeSeparateXYZ'); K.new(vec, sep.inputs[0]); cb = N.new('ShaderNodeCombineXYZ'); ad = N.new('ShaderNodeMath'); K.new(sep.outputs[0], ad.inputs[0]); K.new(sep.outputs[1], ad.inputs[1]); K.new(ad.outputs[0], cb.inputs[0]); K.new(sep.outputs[2], cb.inputs[1]); K.new(cb.outputs[0], br.inputs['Vector'])
                br.inputs['Color1'].default_value = (*dk, 1); br.inputs['Color2'].default_value = (*lt, 1); br.inputs['Mortar'].default_value = (*(k2 or tuple(v * .35 + .03 for v in c)), 1); f = ruido(.55, 5); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = .7; K.new(br.outputs['Color'], mx.inputs[6]); K.new(rampa(f, (.45,) * 3, (1.,) * 3, .3, .62), mx.inputs[7]); K.new(mx.outputs[2], I['Base Color']); iv = N.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; K.new(br.outputs['Fac'], iv.inputs[1]); alto = iv.outputs[0]
            if tex == 'madera':
                mp.inputs['Scale'].default_value = (esc * .22, esc * .6, esc); w = N.new('ShaderNodeTexWave'); w.bands_direction = 'Z'; w.inputs['Scale'].default_value = 3.2; w.inputs['Distortion'].default_value = 9; w.inputs['Detail'].default_value = 3; w.inputs['Detail Scale'].default_value = 1.4; K.new(vec, w.inputs['Vector']); K.new(rampa(w.outputs['Fac'] if 'Fac' in w.outputs else w.outputs[1], dk, lt, .2, .8), I['Base Color']); alto = w.outputs[1]
            if tex == 'corteza':
                mp.inputs['Scale'].default_value = (esc, esc, esc * .13); f = ruido(4.2, 5, .62); K.new(rampa(f, dk, lt, .34, .66), I['Base Color']); alto = f
            if tex == 'agua':
                mp.inputs['Scale'].default_value = (esc * .55, esc, esc); f = ruido(1.0, 5, .5); alto = f
            if tex == 'mojado':                                              # asfalto con charcos: en unas partes espejo, en otras rugoso
                f = ruido(.45, 3, .5); K.new(rampa(f, (.04,) * 3, (r,) * 3, .44, .60), I['Roughness']); K.new(rampa(f, tuple(v * .5 for v in c), c, .44, .60), I['Base Color']); g = ruido(26, 2); alto = g
            if bump and alto is not None: bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .06 if tex != 'agua' else .25; K.new(alto, bp.inputs['Height']); K.new(bp.outputs['Normal'], I['Normal'])
        s.mats[n] = M; return n
    def emi(s, n, c, f, luz=True):
        """material que brilla. luz=False: se ve pero no alumbra (ventanas lejanas: miles, y saldria caro)."""
        nuevo = n not in s.mats; s.mat(n, (0, 0, 0), .5, 0, c, f)
        if nuevo and not luz: s.mats[n].cycles.emission_sampling = 'NONE'
        return n
    # ---- geometria por lotes: una malla por (capa, material)
    def _l(s, m): return s.lotes.setdefault((s.capa, m), ([], []))
    def malla(s, m, V, F): v, fa = s._l(m); n = len(v); v.extend(map(tuple, V)); fa.extend(tuple(i + n for i in q) for q in F)
    def caja(s, m, x0, x1, y0, y1, z0, z1):
        if x1 < x0: x0, x1 = x1, x0
        if y1 < y0: y0, y1 = y1, y0
        if z1 < z0: z0, z1 = z1, z0
        s.malla(m, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)])
    def cuad(s, m, *P): s.malla(m, P, [tuple(range(len(P)))])
    def viga(s, m, a, b, r, n=6, r2=None):
        """cilindro (o cono) de a a b."""
        a, b = Vector(a), Vector(b); d = (b - a); L = d.length
        if L < 1e-6: return
        d.normalize(); u = d.orthogonal().normalized(); w = d.cross(u); r2 = r if r2 is None else r2; V = []
        for p, q in ((a, r), (b, r2)): V += [tuple(p + (u * math.cos(2 * math.pi * i / n) + w * math.sin(2 * math.pi * i / n)) * q) for i in range(n)]
        s.malla(m, V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))])
    def tubo(s, m, P, r, n=6): [s.viga(m, a, b, r, n) for a, b in zip(P, P[1:])]; [s.bola(m, p, r, 6, 4) for p in P[1:-1]]
    def bola(s, m, c, r, n=12, k=8, sx=1, sy=1, sz=1):
        V = [(c[0], c[1], c[2] + r * sz)]
        for j in range(1, k): V += [(c[0] + r * sx * math.sin(math.pi * j / k) * math.cos(2 * math.pi * i / n), c[1] + r * sy * math.sin(math.pi * j / k) * math.sin(2 * math.pi * i / n), c[2] + r * sz * math.cos(math.pi * j / k)) for i in range(n)]
        V.append((c[0], c[1], c[2] - r * sz)); F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
        for j in range(k - 2): F += [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for i in range(n)]
        q = 1 + (k - 2) * n; F += [(q + i, len(V) - 1, q + (i + 1) % n) for i in range(n)]; s.malla(m, V, F)
    def prisma(s, m, P, y0, y1):
        """perfil P [(x, z)] extruido de y0 a y1."""
        n = len(P); s.malla(m, [(x, y0, z) for x, z in P] + [(x, y1, z) for x, z in P], [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
    def prismax(s, m, P, x0, x1):
        """perfil P [(y, z)] extruido de x0 a x1."""
        n = len(P); s.malla(m, [(x0, y, z) for y, z in P] + [(x1, y, z) for y, z in P], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    # ---- luz
    def punto(s, p, c, w, r=.1, brillo=False): d = bpy.data.lights.new('p', 'POINT'); d.color, d.energy, d.shadow_soft_size = c, w, r; o = bpy.data.objects.new('p', d); o.location = p; o.visible_glossy = brillo; s.sc.collection.objects.link(o); s.luces.append(o); return o
    def area(s, p, mira, c, w, sx=1, sy=None):
        d = bpy.data.lights.new('a', 'AREA'); d.color, d.energy, d.size = c, w, sx
        if sy: d.shape = 'RECTANGLE'; d.size_y = sy
        o = bpy.data.objects.new('a', d); o.location = p; o.rotation_euler = (Vector(mira) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); s.sc.collection.objects.link(o); s.luces.append(o); o.visible_camera = False; return o
    def sol(s, d_, c, w, ang=.6): d = bpy.data.lights.new('s', 'SUN'); d.color, d.energy, d.angle = c, w, math.radians(ang); o = bpy.data.objects.new('s', d); o.rotation_euler = Vector(d_).to_track_quat('-Z', 'Y').to_euler(); s.sc.collection.objects.link(o); return o
    def foco(s, p, mira, c, w, ang=60, bl=.3): d = bpy.data.lights.new('f', 'SPOT'); d.color, d.energy, d.spot_size, d.spot_blend = c, w, math.radians(ang), bl; o = bpy.data.objects.new('f', d); o.location = p; o.rotation_euler = (Vector(mira) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o.visible_glossy = False; s.sc.collection.objects.link(o); return o
    def mundo(s, C, f=1.):
        """cielo: [(altura -1..1, color)] degradado vertical."""
        w = bpy.data.worlds.new('w'); s.sc.world = w; w.use_nodes = True; N, K = w.node_tree.nodes, w.node_tree.links; b = next(x for x in N if x.type == 'BACKGROUND'); t = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); K.new(t.outputs['Generated'], sp.inputs[0]); m = N.new('ShaderNodeMapRange'); m.inputs[1].default_value = -1; K.new(sp.outputs[2], m.inputs[0]); q = N.new('ShaderNodeValToRGB'); K.new(m.outputs[0], q.inputs[0]); e = q.color_ramp.elements
        for i, (h, c) in enumerate(C):
            x = e[i] if i < 2 else e.new((h + 1) / 2); x.position = (h + 1) / 2; x.color = (*c, 1)
        K.new(q.outputs[0], b.inputs[0]); b.inputs[1].default_value = f
    # ---- a Blender
    def arma(s):
        for (c, m), (V, F) in s.lotes.items():
            me = bpy.data.meshes.new(f'{c}_{m}'); me.from_pydata(V, [], F); me.materials.append(s.mats[m]); m in getattr(s, 'suave', ()) and me.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new(f'{c}_{m}', me); s.sc.collection.objects.link(o); s.obs.setdefault(c, []).append(o)
        s.lotes = {}
    def camara(s, x, z, dist, u=33., w=889, h=400, yh=0., y=None):
        """camara de frente: a `dist` metros del plano de juego (y=0), ahi un metro mide u unidades. w x h: lo que se rinde (unidades). yh: altura del horizonte en la imagen, desde el centro (unidades)."""
        d = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', d); s.sc.collection.objects.link(o); o.location = (x, -dist if y is None else y, z); o.rotation_euler = (math.pi / 2, 0, 0); f = dist * u; d.sensor_fit = 'HORIZONTAL'; d.sensor_width = 36; d.lens = 36 * f / w; d.shift_y = -yh / w; d.clip_end = 20000; d.clip_start = .05; s.sc.camera = o; s.w, s.h, s.f = w, h, f; return o
    def edificio(s, x, y, w, d, h, m, vs, p=.3, pv=3.2, hv=3.5, z0=0., pisos=None, borde=None, tipo=0, base=4.):
        """torre lejana con ventanas de verdad (hundidas), cornisas y azotea. vs: materiales de ventana [(nombre, peso)], el ultimo es apagada. tipo 0 ladrillo con ventanas sueltas, 1 oficinas por franjas, 2 cristal."""
        r = s.rnd; B = borde or m; s.caja(m, x - w / 2, x + w / 2, y, y + d, z0, z0 + h)
        nz = int((h - base - 1.5) / hv); on = [v for v, _ in vs[:-1]]; pe = [q for _, q in vs[:-1]]; no = vs[-1][0]
        def cara(P, n, largo):
            for j in range(nz):
                z = z0 + base + j * hv; piso = r.random() < .12; col = r.choices(on, pe)[0]
                for i in range(n):
                    a, b = (i + (.22 if tipo != 1 else .06)) * largo / n, (i + (.78 if tipo != 1 else .94)) * largo / n; q = p * (2.6 if piso else .85); v = (col if piso and r.random() < .8 else r.choices(on, pe)[0]) if r.random() < q else no; alto = hv * (.56 if tipo == 0 else .62 if tipo == 1 else .82)
                    s.cuad(v, P(a, z), P(b, z), P(b, z + alto), P(a, z + alto))
        cara(lambda u, z: (x - w / 2 + u, y - .06, z), max(2, int(w / pv)), w); cara(lambda u, z: (x - w / 2 - .06, y + d - u, z), max(2, int(d / pv)), d); cara(lambda u, z: (x + w / 2 + .06, y + u, z), max(2, int(d / pv)), d)
        for z in [z0 + h] + ([z0 + h * .62] if tipo == 0 and h > 40 else []): s.caja(B, x - w / 2 - .5, x + w / 2 + .5, y - .5, y + d + .5, z - .9, z + .5)
        return z0 + h
    def azotea(s, x, y, w, d, h, m, luz=None):
        """lo que hay arriba: cuarto de maquinas, tanque de agua, antenas, aires."""
        r = s.rnd; s.caja(m, x - w * .18, x + w * .22, y + d * .3, y + d * .7, h, h + 3.4)
        if r.random() < .6: a = x - w * .3; [s.viga(m, (a + i * 1.3, y + d * .4 + j * 1.3, h), (a + i * 1.1, y + d * .4 + j * 1.1, h + 2.6), .14, 4) for i in (-1, 1) for j in (-1, 1)]; s.viga(m, (a, y + d * .4, h + 2.6), (a, y + d * .4, h + 6.2), 1.9, 10); s.viga(m, (a, y + d * .4, h + 6.2), (a, y + d * .4, h + 7.6), 2.05, 10, .1)
        if r.random() < .55: a = x + w * r.uniform(-.1, .35); t = r.uniform(6, 16); s.viga(m, (a, y + d * .5, h), (a, y + d * .5, h + t), .16, 4); [s.viga(m, (a - 1.4, y + d * .5, h + t * q), (a + 1.4, y + d * .5, h + t * q), .09, 4) for q in (.6, .8)]; luz and s.bola(luz, (a, y + d * .5, h + t), .5, 6, 4)
        for i in range(r.randrange(2, 5)): a = x + r.uniform(-.42, .42) * w; s.caja(m, a - 1, a + 1, y + 1, y + 3, h, h + 1.5)
    def rinde(s, nom, capas=None, px=2., n=48, trans=True, solo=None, mira='AgX', luz=0., contraste='AgX - Medium High Contrast', oculta=(), brillo=None, mundo=None, negro=False, recorte=None):
        """capas: las que se ven (las demas iluminan y se reflejan). oculta: capas que ni eso. Devuelve la ruta del PNG de 16 bits con alfa."""
        s.arma(); sc = s.sc; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = n; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.max_bounces = 6; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False; sc.render.film_transparent = trans; sc.render.resolution_x, sc.render.resolution_y = int(s.w * px), int(s.h * px); sc.render.resolution_percentage = 100
        sc.view_settings.view_transform = mira
        try: sc.view_settings.look = contraste
        except TypeError: pass
        sc.view_settings.exposure = luz; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '16'
        for k, O in s.obs.items():
            for o in O: o.visible_camera = capas is None or k in capas; o.hide_render = k in oculta; o.visible_glossy = brillo is None or k in brillo
        bg = next((x for x in s.sc.world.node_tree.nodes if x.type == 'BACKGROUND'), None) if s.sc.world else None; f0 = bg.inputs[1].default_value if bg else 0; K = s.sc.world.node_tree.links if bg else None; de = bg.inputs[0].links[0].from_socket if bg and bg.inputs[0].links else None
        if mundo is not None and bg:                                          # otro cielo solo para esta toma: un color plano
            if de: K.remove(bg.inputs[0].links[0])
            bg.inputs[0].default_value = (*mundo, 1); bg.inputs[1].default_value = 1
        if recorte: s.sc.camera.data.clip_start, s.sc.camera.data.clip_end = recorte
        vl = s.sc.view_layers[0]
        if negro:
            if 'negro' not in s.mats: s.mat('negro', (0, 0, 0), 1.); s.mats['negro'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0
        cam_ = []
        if negro:
            for k, O in s.obs.items():
                if k in negro:
                    for o in O: cam_.append((o, o.data.materials[0])); o.data.materials[0] = s.mats['negro']
        p = f'{OUT}/{nom}.png'; c.samples = n; sc.render.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True)
        for o, m in cam_: o.data.materials[0] = m
        if mundo is not None and bg:
            bg.inputs[1].default_value = f0
            if de: K.new(de, bg.inputs[0])
        if recorte: s.sc.camera.data.clip_start, s.sc.camera.data.clip_end = .05, 20000
        print(f'RENDER {nom} {time.time() - t:.1f}s', flush=True); return p

def lee_(nom):
    """imagen rendida, RGBA 0..1 (color sin multiplicar por el alfa)."""
    import cv2; a = cv2.imread(f'{OUT}/{nom}.png', -1).astype(np.float32) / 65535
    return np.dstack([a[..., 2::-1], a[..., 3] if a.shape[2] == 4 else np.ones(a.shape[:2], np.float32)])
