"""Ayudas para montar escenas 3D en Blender (bpy) y sacar cada grupo de luces por separado."""
import bpy, math, random, os, numpy as np
from mathutils import Vector, Matrix
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 4; c.transmission_bounces = 8; c.volume_bounces = 0; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.sample_clamp_direct = 0; c.blur_glossy = .5
    sc.view_settings.view_transform = 'Raw' if 'Raw' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; return sc
def world(rgb, k=1.0, group=None):
    n = bpy.context.scene.world.node_tree.nodes; b = n.get('Background') or n.new('ShaderNodeBackground'); b.inputs[0].default_value = (*rgb, 1); b.inputs[1].default_value = k
    if group: lg(group); bpy.context.scene.world.lightgroup = group
def lg(name):
    vl = bpy.context.view_layer
    if name not in [g.name for g in vl.lightgroups]: vl.lightgroups.add(name=name)
    return name
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mat(name, base=(.02, .02, .03), rough=.5, metal=0, emit=None, ek=0, spec=.5, trans=0, ior=1.45, coat=0, alpha=1):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; I = b.inputs
    I['Base Color'].default_value = (*base, 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['IOR'].default_value = ior
    if 'Specular IOR Level' in I: I['Specular IOR Level'].default_value = spec
    if 'Transmission Weight' in I: I['Transmission Weight'].default_value = trans
    if 'Coat Weight' in I: I['Coat Weight'].default_value = coat
    if emit: I['Emission Color'].default_value = (*emit, 1); I['Emission Strength'].default_value = ek
    return m
def emi(name, rgb, k):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); o = t.nodes.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value = (*rgb, 1); e.inputs[1].default_value = k; t.links.new(e.outputs[0], o.inputs[0]); return m
def mesh(name, V, F, m=None, group=None, smooth=False, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(int(i) for i in q) for q in F]); me.update()
    if uv is not None:
        l = me.uv_layers.new(name='uv'); k = 0
        for p in me.polygons:
            for li in p.loop_indices: l.data[li].uv = uv[k]; k += 1
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    if m: me.materials.append(m)
    if group: o.lightgroup = lg(group)
    return link(o)
def box(x, y, z, w, d, h, m=None, group=None, rz=0, name='box'):
    """caja con base en z (centro x,y)"""
    a, b = w / 2, d / 2; V = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h)]; F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = mesh(name, V, F, m, group); o.location = (x, y, z); o.rotation_euler = (0, 0, rz); return o
def cyl(p, q, r, m=None, group=None, n=16, r2=None, caps=True, smooth=True):
    p, q = Vector(p), Vector(q); d = (q - p); L = d.length; z = d.normalized(); x = z.orthogonal().normalized(); y = z.cross(x); r2 = r if r2 is None else r2; V = []; F = []
    for k, (c, rr) in enumerate(((p, r), (q, r2))):
        for i in range(n): a = 2 * math.pi * i / n; V.append(c + (x * math.cos(a) + y * math.sin(a)) * rr)
    for i in range(n): j = (i + 1) % n; F.append((i, j, n + j, n + i))
    if caps: F += [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    return mesh('cyl', V, F, m, group)
def sph(c, r, m=None, group=None, seg=32, rings=16, sc=(1, 1, 1)):
    V = [(0, 0, 1)]; F = []
    for i in range(1, rings):
        a = math.pi * i / rings
        for j in range(seg): b = 2 * math.pi * j / seg; V.append((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)))
    V.append((0, 0, -1)); n = len(V) - 1
    for j in range(seg): F.append((0, 1 + j, 1 + (j + 1) % seg)); F.append((n, n - seg + (j + 1) % seg, n - seg + j))
    for i in range(rings - 2):
        for j in range(seg): a, b = 1 + i * seg + j, 1 + i * seg + (j + 1) % seg; F.append((a, a + seg, b + seg, b))
    o = mesh('sph', V, F, m, group, smooth=True); o.location = c; o.scale = (r * sc[0], r * sc[1], r * sc[2]); return o
def light(kind, loc, rgb, k, group, size=.2, target=None, spot=60, blend=.6):
    l = bpy.data.lights.new('l', kind); l.color = rgb; l.energy = k
    if kind == 'AREA': l.size = size
    elif kind in ('POINT', 'SPOT'): l.shadow_soft_size = size
    if kind == 'SPOT': l.spot_size = math.radians(spot); l.spot_blend = blend
    o = bpy.data.objects.new('l', l); o.location = loc; o.lightgroup = lg(group)
    if target is not None: o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return link(o)
def camera(loc, target, lens=35, fstop=None, focus=5, roll=0, blades=0):
    c = bpy.data.cameras.new('cam'); o = link(bpy.data.objects.new('cam', c)); o.location = loc; q = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y'); o.rotation_euler = (q @ Matrix.Rotation(math.radians(roll), 4, 'Z').to_quaternion()).to_euler(); c.lens = lens; c.clip_end = 5000
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus; c.dof.aperture_blades = blades
    bpy.context.scene.camera = o; return o
def fog(lo, hi, density=.01, aniso=.4, rgb=(.6, .75, 1)):
    m = bpy.data.materials.new('fog'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); v = t.nodes.new('ShaderNodeVolumeScatter'); o = t.nodes.new('ShaderNodeOutputMaterial'); v.inputs['Color'].default_value = (*rgb, 1); v.inputs['Density'].default_value = density; v.inputs['Anisotropy'].default_value = aniso; t.links.new(v.outputs[0], o.inputs['Volume'])
    c = [(a + b) / 2 for a, b in zip(lo, hi)]; return box(c[0], c[1], lo[2], hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], m, name='fog')
def image(name, arr, linear=True):
    """textura a partir de un array HxWx3/4 (0..1)"""
    h, w = arr.shape[:2]; im = bpy.data.images.new(name, w, h, float_buffer=True); a = np.ones((h, w, 4), np.float32); a[..., :arr.shape[2]] = arr; im.colorspace_settings.name = 'Non-Color' if linear else 'sRGB'; im.pixels.foreach_set(a[::-1].ravel()); im.pack(); return im
def texmat(name, img, k=1.0, base=(.01, .012, .02), rough=.4, emit=True, interp='Linear'):
    m = mat(name, base, rough); t = m.node_tree; b = t.nodes['Principled BSDF']; n = t.nodes.new('ShaderNodeTexImage'); n.image = img; n.interpolation = interp
    if emit: t.links.new(n.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = k
    else: t.links.new(n.outputs[0], b.inputs['Base Color'])
    return m
def noise_rough(m, scale=3, lo=.05, hi=.5, bump=.02, bscale=60, pud=None):
    """asfalto/agua: rugosidad y relieve por ruido"""
    t = m.node_tree; b = t.nodes['Principled BSDF']; tc = t.nodes.new('ShaderNodeTexCoord'); n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 6; r = t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .35; r.inputs[2].default_value = .65; r.inputs[3].default_value = lo; r.inputs[4].default_value = hi
    t.links.new(tc.outputs['Object'], n.inputs['Vector']); t.links.new(n.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], b.inputs['Roughness'])
    n2 = t.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = bscale; n2.inputs['Detail'].default_value = 4; t.links.new(tc.outputs['Object'], n2.inputs['Vector']); bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02; t.links.new(n2.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal']); return m
def person(rnd, x, y, m, h=1.72, arms=0, turn=0):
    """silueta de publico: torso, hombros, cabeza y brazos"""
    s = h / 1.72; sph((x, y, 1.02 * s), .30 * s, m, None, 12, 8, (.82, .52, 1.35)); sph((x, y, 1.32 * s), .23 * s, m, None, 12, 8, (1.05, .55, .62)); sph((x + turn * .03, y, 1.60 * s), .115 * s, m, None, 14, 10, (.9, 1, 1.18)); cyl((x, y, 1.38 * s), (x, y, 1.52 * s), .055 * s, m, n=8)
    if rnd.random() < .35: sph((x + turn * .03, y + .03, 1.63 * s), .135 * s, m, None, 12, 8, (1.05, 1, 1.05))
    for q in ((), (rnd.choice([-1, 1]),), (-1, 1))[arms]:
        sh = Vector((x + q * .20 * s, y, 1.36 * s)); el = sh + Vector((q * rnd.uniform(.08, .22), 0, rnd.uniform(.14, .30))) * s; ha = el + Vector((-q * rnd.uniform(-.06, .12), 0, rnd.uniform(.22, .30))) * s; cyl(sh, el, .052 * s, m, r2=.044 * s, n=8); cyl(el, ha, .044 * s, m, r2=.034 * s, n=8); sph(ha + Vector((0, 0, .05 * s)), .052 * s, m, None, 8, 6, (.8, .6, 1.3))
def main(build):
    """uso comun: escena.py salida ancho alto muestras [variante]"""
    import sys, time
    out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); v = sys.argv[5] if len(sys.argv) > 5 else ''; build(v); t = time.time(); R = render(out + '.exr', w, h, spp); print(os.path.basename(out), [n for n in R['_names'] if n not in ('Combined', 'Combined#a', 'Depth.Z')], 'segundos', round(time.time() - t, 1))
    np.savez(out + '.npz', **{k: v for k, v in R.items() if k != '_names'})
BL, AZ, IC, PK, CY = (.02, .09, 1), (.05, .26, 1), (.50, .76, 1), (1, .10, .40), (.03, .55, 1)
def render(path, w, h, spp=96, film=False, exposure=0):
    """guarda EXR multicapa y devuelve {grupo: HxWx3} lineal (y 'alpha' y 'depth')"""
    import OpenEXR
    sc = bpy.context.scene; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; sc.cycles.samples = spp; r.film_transparent = film; r.use_persistent_data = False
    s = r.image_settings
    if hasattr(s, 'media_type'): s.media_type = 'MULTI_LAYER_IMAGE'
    s.file_format = 'OPEN_EXR_MULTILAYER'; s.color_depth = '16'; vl = bpy.context.view_layer; vl.use_pass_z = True; vl.use_pass_combined = True; vl.cycles.denoising_store_passes = True
    r.filepath = path; bpy.ops.render.render(write_still=True); p = path if os.path.exists(path) else path + '.exr'
    f = OpenEXR.File(p); out = {}
    for q in f.parts:
        for n, c in q.channels.items():
            k = n.replace('ViewLayer.', '').replace('Combined_', ''); a = np.array(c.pixels, np.float32)
            if a.ndim == 3: out[k] = a[..., :3]
            else: out[k] = a
            if a.ndim == 3 and a.shape[2] == 4: out[k + '#a'] = a[..., 3]
    from oidn import denoise
    al, no = out.get('Denoising Albedo'), out.get('Denoising Normal')
    if al is not None: al = al[..., :3]
    if no is not None: no = no[..., :3]
    for g in [l.name for l in vl.lightgroups]:
        if g in out: out[g] = denoise(out[g], al, no)
    for k in [k for k in out if 'Noisy' in k or 'Denoising' in k]: out.pop(k)
    out['_names'] = sorted(out); os.remove(p); return out
