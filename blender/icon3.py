import sys, json, math
sys.path.insert(0, '.')
import bpy, bmesh, mathutils, random
from math import radians as R
from toy import reset_scene, outline, mat, sphere, box, cyl, empty
from figure import soldier, rider_on_horse
from buildings import fort
L = json.load(open('../looks.json'))
OUT = '/home/claude/work/blender/out/'

def look(o, t):
    o.rotation_euler = (mathutils.Vector(t) - o.location).to_track_quat('-Z', 'Y').to_euler()

def white_flag(parent):
    me = bpy.data.meshes.new('cloth'); bm = bmesh.new()
    nx, nz = 14, 8; W, H = 1.05, 0.72; vs = []
    for i in range(nx + 1):
        row = []
        for j in range(nz + 1):
            x = i / nx * W; z = 1.78 - j / nz * H
            y = 0.10 * math.sin(i / nx * 6.0) * (i / nx)
            row.append(bm.verts.new((x + 0.03, y, z - 0.06 * (i / nx) ** 1.5)))
        vs.append(row)
    for i in range(nx):
        for j in range(nz):
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    bm.to_mesh(me); o = bpy.data.objects.new('cloth', me); bpy.context.scene.collection.objects.link(o)
    for p in o.data.polygons: p.use_smooth = True
    o.modifiers.new('s', 'SOLIDIFY').thickness = 0.03
    o.data.materials.append(mat('#fbfaf5', 0.7, emit=0.25)); o.parent = parent
    cyl((0, 0, 0.8), 0.045, 2.1, mat('#6b4428', 0.6), parent=parent, verts=10)
    sphere((0, 0, 1.88), (0.08, 0.08, 0.08), mat('#d9b44a', 0.3, 0.7), parent, seg=10)

def fleer():
    P = dict(L['troops']['patricios']['e']); P['skin'] = '#e8b08a'; P['weapon'] = 'none'
    r = empty('fleer'); soldier(P, 'e', {'walk': 1.0, 'atk': 4}, root=r)
    z = 1.62; Wm = mat('#ffffff', 0.3); B = mat('#111111', 0.2)
    for sx in (-1, 1):
        sphere((sx * 0.15, -0.36, z + 0.05), (0.11, 0.05, 0.13), Wm, r, seg=16)
        sphere((sx * 0.15, -0.405, z + 0.03), (0.04, 0.02, 0.045), B, r, seg=10)
        box((sx * 0.16, -0.37, z + 0.25), (0.15, 0.04, 0.04), mat('#2a1c12', 0.7), rot=(0, R(-sx * 20), 0), parent=r, bevel=0.015)
    sphere((0, -0.38, z - 0.18), (0.09, 0.045, 0.12), mat('#4a1010', 0.5), r, seg=14)
    for (x, zz) in ((0.45, z + 0.18), (-0.47, z + 0.28)):
        sphere((x, -0.12, zz), (0.055, 0.055, 0.09), mat('#9fe0ff', 0.1), r, seg=10)
    # bandera blanca en alto, en la mano libre
    fl = empty('flag', (-0.66, 0.0, 1.45), r); fl.rotation_euler = (0, R(-6), R(100)); white_flag(fl)
    neck = empty('neck', (0, 0, 1.40), r)
    for o in list(r.children):
        if o is neck or o.type == 'EMPTY' and o.name.startswith(('pv', 'leg', 'flag')): continue
        if o.location.z > 1.39:
            mw = o.matrix_world.copy(); o.parent = neck; o.location = (o.location.x, o.location.y, o.location.z - 1.40)
    neck.rotation_euler = (0, 0, R(-95))
    r.location = (1.0, 0.1, 0); r.rotation_euler = (R(16), 0, R(80)); r.scale = (1.12, 1.12, 1.12)
    return r

def chaser(k, pos, pose, yaw, mounted=False):
    P = dict(L['troops'][k]['p']); P['skin'] = '#d9a27a'; P['mustache'] = True
    if mounted: r, _ = rider_on_horse(P, 'p', pose)
    else: r = empty('c'); soldier(P, 'p', pose, root=r)
    z = 1.62 + (1.15 if mounted else 0)
    r.location = pos; r.rotation_euler = (R(10), 0, R(yaw))
    return r

def world(sc):
    sc.render.film_transparent = False
    w = sc.world.node_tree.nodes['Background']; w.inputs[0].default_value = (0.40, 0.70, 1.0, 1); w.inputs[1].default_value = 0.9
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 20, 0)); g = bpy.context.object
    m = bpy.data.materials.new('g'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = 3
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.16, 0.42, 0.08, 1); cr.color_ramp.elements[1].color = (0.32, 0.62, 0.14, 1)
    nt.links.new(tx.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.9
    g.data.materials.append(m)
    box((0, 0.6, 0.01), (30, 2.6, 0.02), mat('#d2a06a', 0.95), bevel=0.0)
    rr = random.Random(5)
    for i in range(60):
        x = rr.uniform(-12, 12); y = rr.uniform(3.2, 18)
        s = rr.uniform(0.3, 0.75); sphere((x, y, s * 0.5), (s, s, s * 0.8), mat(rr.choice(['#5e9c3c', '#6aa842', '#4f8a34']), 0.8), seg=12)
    for (x, y, z, k) in ((-7, 30, 9, 1.8), (5, 34, 11, 2.2), (14, 30, 8, 1.6)):
        for j in range(4): sphere((x + j * k * 0.7, y, z + (0.4 if j in (1, 2) else 0)), (k, k * 0.8, k * 0.75), mat('#ffffff', 0.9), seg=16)
    for i in range(4):
        sphere((0.75 - i * 0.28, 0.35 + rr.uniform(-0.2, 0.2), 0.14 + i * 0.02), (0.15 + i * 0.03,) * 3, mat('#ead9b6', 0.95), seg=10)
    f = empty('f', (-6.5, 9, 0)); before = set(bpy.data.objects); fort('p', 0)
    for o in set(bpy.data.objects) - before:
        if o.parent is None and o.type in ('MESH', 'EMPTY') and o.name != 'f': o.parent = f
    f.scale = (1.2, 1.2, 1.2); f.rotation_euler = (0, 0, R(10))

def build(res, wide):
    sc = reset_scene(res, 24 if res < 1000 else 64); outline(sc, 1.25 * res / 512 / (1.5 if wide else 1))
    world(sc)
    fleer()
    chaser('patricios', (-0.9, 0.55, 0), {'walk': 1.0, 'atk': 2}, 84)
    chaser('patricios', (-1.8, 1.25, 0), {'walk': -1.0, 'atk': 2}, 84)
    chaser('granaderos', (-3.5, 0.9, 0), {'walk': 1.0, 'atk': 3}, 84, mounted=True)
    cam = bpy.data.cameras.new('cam'); cam.lens = 40 / (1.5 if wide else 1)
    o = bpy.data.objects.new('cam', cam); sc.collection.objects.link(o); sc.camera = o
    o.location = (-0.1, -7.6, 2.6); look(o, (-0.35, 0.6, 1.35))
    sc.render.filepath = OUT + ('icon3_wide.png' if wide else 'icon3.png'); bpy.ops.render.render(write_still=True)

build(int(sys.argv[-2]), sys.argv[-1] == 'wide')
