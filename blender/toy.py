"""Constructor de muñequitos estilo juguete para Fortines (bpy, Blender 5.x).
Todo es geometría primitiva suave: cabezas grandes, cuerpos redondos, colores vivos."""
import bpy, math, mathutils
from math import radians as R

def hex2lin(h):
    h = h.strip()
    if h.startswith('rgb'):
        v = [int(x) / 255 for x in h[h.index('(') + 1:h.index(')')].split(',')[:3]]
    else:
        h = h.lstrip('#'); v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (*[f(c) for c in v], 1.0)

_mats = {}
def mat(color, rough=0.5, metal=0.0, emit=0.0, sat=1.0):
    key = (color, rough, metal, emit, sat)
    if key in _mats and _mats[key].name in bpy.data.materials:
        return _mats[key]
    m = bpy.data.materials.new('m_' + color.replace('#', '').replace(',', '_')[:20])
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    c = list(hex2lin(color))
    if sat != 1.0:
        g = sum(c[:3]) / 3; c = [max(0, g + (x - g) * sat) for x in c[:3]] + [1]
    b.inputs['Base Color'].default_value = c
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    try:
        b.inputs['Coat Weight'].default_value = 0.25
        b.inputs['Coat Roughness'].default_value = 0.35
    except Exception:
        pass
    if emit:
        b.inputs['Emission Color'].default_value = c
        b.inputs['Emission Strength'].default_value = emit
    _mats[key] = m
    return m

def _finish(o, m, smooth=True, parent=None, sub=0):
    if m is not None:
        o.data.materials.clear(); o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    if sub:
        md = o.modifiers.new('s', 'SUBSURF'); md.levels = sub; md.render_levels = sub
    if parent is not None:
        o.parent = parent
    return o

def sphere(loc, scale, m, parent=None, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc)
    o = bpy.context.object; o.scale = scale
    return _finish(o, m, parent=parent)

def cyl(loc, r, depth, m, rot=(0, 0, 0), parent=None, verts=24, r2=None, bevel=0.0):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    if bevel:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 3; md.limit_method = 'ANGLE'
    return _finish(o, m, parent=parent)

def box(loc, size, m, rot=(0, 0, 0), parent=None, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = size
    if bevel:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 3
    return _finish(o, m, parent=parent)

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if parent: o.parent = parent
    return o

# ------------------------------------------------------------------ escena
def reset_scene(res=128, samples=20):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.cycles.max_bounces = 4
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = res
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.0
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.78, 0.72, 0.62, 1); bg.inputs[1].default_value = 0.55
    # sol cálido desde arriba-izquierda, relleno frío
    bpy.ops.object.light_add(type='SUN', rotation=(R(40), R(-28), R(-35)))
    s = bpy.context.object.data; s.energy = 3.2; s.color = (1, 0.95, 0.85); s.angle = R(12)
    bpy.ops.object.light_add(type='SUN', rotation=(R(70), R(30), R(150)))
    s = bpy.context.object.data; s.energy = 0.8; s.color = (0.75, 0.85, 1.0); s.angle = R(30)
    return sc

def outline(sc, px=1.2):
    """Contorno tipo dibujo animado con Freestyle (se lee mejor chiquito)."""
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = 'ABSOLUTE'; sc.render.line_thickness = px
    vl = sc.view_layers[0]; vl.use_freestyle = True
    fs = vl.freestyle_settings
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new('l')
    ls.select_by_visibility = True; ls.select_by_edge_types = True
    ls.select_silhouette = True; ls.select_border = True; ls.select_crease = False
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new('ls')
    ls.linestyle.color = (0.10, 0.07, 0.05); ls.linestyle.thickness = px

def camera_unit(sc, elev=42, scale=3.2, target=(0, 0, 1.05)):
    """Cámara ortográfica a 3/4 mirando desde -Y (frente al jugador)."""
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = scale
    o = bpy.data.objects.new('cam', cam); sc.collection.objects.link(o); sc.camera = o
    e = R(elev); d = 20
    o.location = (target[0], target[1] - d * math.cos(e), target[2] + d * math.sin(e))
    o.rotation_euler = (R(90 - elev), 0, 0)
    return o

def camera_top(sc, w, h, px_per_unit):
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'
    cam.ortho_scale = max(w, h)
    o = bpy.data.objects.new('cam', cam); sc.collection.objects.link(o); sc.camera = o
    o.location = (w / 2, -h / 2, 50); o.rotation_euler = (0, 0, 0)
    sc.render.resolution_x = int(w * px_per_unit); sc.render.resolution_y = int(h * px_per_unit)
    return o

def render(sc, path):
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
