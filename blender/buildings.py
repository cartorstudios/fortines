"""Edificios de juguete para Fortines, con la misma cámara que el mapa."""
import bpy, math, random, sys
from math import radians as R
sys.path.insert(0, '.')
from toy import mat, sphere, cyl, box, empty, reset_scene, outline
from figure import soldier, SIDE, bright
import map as M

def flag(x, y, z, side, h=1.6, w=0.9, parent=None, tilt=0):
    cyl((x, y, z + h / 2), 0.05, h, mat('#5a3a22', 0.6), verts=8, parent=parent)
    sphere((x, y, z + h + 0.05), (0.08, 0.08, 0.08), mat('#e2bd4e', 0.3, 0.7), parent, seg=8)
    cols = SIDE[side]['flag']
    sh = w * 0.22
    for i, c in enumerate(cols):
        box((x + w / 2 + 0.03, y, z + h - sh / 2 - i * sh), (w, 0.05, sh), mat(c, 0.6), rot=(0, 0, R(tilt)), parent=parent, bevel=0.01)
    if side == 'p':  # sol de mayo
        sphere((x + w / 2 + 0.03, y - 0.04, z + h - sh * 1.5), (sh * 0.35, 0.02, sh * 0.35), mat('#f2c230', 0.4, 0.3), parent, seg=10)

def palisade(cx, cy, r, n, state, rr, gate=True):
    woods = [mat(c, 0.75) for c in ('#9a6a3e', '#a8784a', '#8a5c34')]
    tip = mat('#c89a64', 0.7)
    for i in range(n):
        a = i / n * 6.283 + 0.0
        if gate and abs(math.atan2(math.sin(a + 1.5708), math.cos(a + 1.5708))) < 0.32:
            continue  # puerta hacia el frente (-Y)
        if state == 2 and rr.random() < 0.55: continue
        if state == 1 and rr.random() < 0.15: continue
        h = rr.uniform(1.5, 1.9) * (rr.uniform(0.3, 0.6) if state == 2 else 1)
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
        tilt = (rr.uniform(-25, 25) if state >= 1 and rr.random() < 0.4 else rr.uniform(-3, 3))
        o = cyl((x, y, h / 2), 0.21, h, woods[i % 3], rot=(R(tilt), R(rr.uniform(-4, 4)), 0), verts=10, bevel=0.03)
        if state < 2:
            cyl((x, y, h + 0.14), 0.21, 0.3, tip, r2=0.02, rot=(R(tilt), 0, 0), verts=10)
    # travesaño
    if state < 2:
        for k in range(2):
            pass

def fort(side, state=0, seed=3):
    rr = random.Random(seed)
    palisade(0, 0, 2.2, 26, state, rr)
    wood = mat('#8a5c34', 0.75); plat = mat('#b07a44', 0.7); roof = mat('#c8573a', 0.6)
    # piso de tierra adentro
    cyl((0, 0, 0.02), 2.1, 0.04, mat('#c9a06a', 0.95), verts=32)
    if state == 2:
        for i in range(6):
            box((rr.uniform(-1.5, 1.5), rr.uniform(-1.5, 1.5), 0.12), (rr.uniform(0.8, 1.6), 0.2, 0.2), mat('#3a2a1e', 0.9), rot=(0, 0, rr.uniform(0, 3)), bevel=0.03)
        cyl((0, 0, 0.03), 1.6, 0.03, mat('#2a2018', 0.95), verts=24)
        return
    th = 3.3 if state == 0 else 2.9
    lean = 0 if state == 0 else 9
    tw = empty('tower', (0, 0.3, 0)); tw.rotation_euler = (R(lean), R(lean * 0.6), 0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl((sx * 0.6, sy * 0.6, th / 2), 0.13, th, wood, verts=10, parent=tw)
    for sgn in (-1, 1):
        box((0, -0.6, th * 0.45), (0.1, 0.1, 1.6), wood, rot=(0, R(sgn * 50), 0), parent=tw, bevel=0.02)
    box((0, 0, th), (1.7, 1.7, 0.16), plat, parent=tw, bevel=0.04)
    for sx in (-1, 1):
        box((sx * 0.82, 0, th + 0.32), (0.08, 1.7, 0.5), plat, parent=tw, bevel=0.02)
        box((0, sx * 0.82, th + 0.32), (1.7, 0.08, 0.5), plat, parent=tw, bevel=0.02)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.45, radius2=0.05, depth=0.9, location=(0, 0, th + 1.5), rotation=(0, 0, R(45)))
    o = bpy.context.object; o.parent = tw; o.data.materials.append(roof)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl((sx * 0.7, sy * 0.7, th + 0.75), 0.06, 0.9, wood, verts=8, parent=tw)
    flag(0, 0, th + 1.9, side, 1.5, 1.2, parent=tw)
    # centinela
    P = {'skin': '#d9a27a', 'coat': SIDE[side]['cloth'] if side == 'p' else '#c8322a', 'trim': '#ffffff' if side == 'p' else '#f2c94c',
         'pants': '#efe8d8', 'hat': 'shako', 'weapon': 'musket', 'belt': '#ffffff', 'plume': '#ffffff' if side == 'p' else '#1a1a1a'}
    if side == 'p': P['coat'] = '#25407a'; P['trim'] = '#d8352a'
    sr = empty('sentinel', (0.2, -0.3, th + 0.08), tw); sr.scale = (0.55, 0.55, 0.55)
    soldier(P, side, {'walk': 0}, root=sr)
    # barriles y una bolsa
    cyl((-1.2, -0.6, 0.35), 0.28, 0.7, mat('#8a5a32', 0.7), verts=14, bevel=0.04)
    cyl((1.25, 0.5, 0.35), 0.28, 0.7, mat('#8a5a32', 0.7), verts=14, bevel=0.04)
    if state == 1:
        for i in range(4):
            box((rr.uniform(-1.7, 1.7), rr.uniform(-1.7, 1.7), 0.08), (0.7, 0.18, 0.15), mat('#5a3a22', 0.9), rot=(0, 0, rr.uniform(0, 3)), bevel=0.03)

def cmd(side, state=0, seed=5):
    rr = random.Random(seed)
    wall = mat('#f4ecdc', 0.8); roof = mat('#cf5a36', 0.55); roof2 = mat('#b8482a', 0.55)
    dark = mat('#4a3020', 0.6); trim = mat('#7fc1f0' if side == 'p' else '#e2bd4e', 0.5)
    base = mat('#c9a06a', 0.95)
    cyl((0, 0, 0.02), 4.2, 0.04, base, verts=40)
    if state == 2:
        box((0, 0.3, 0.45), (6.5, 2.8, 0.9), mat('#d8cfc0', 0.9), bevel=0.15)
        for i in range(14):
            box((rr.uniform(-3.4, 3.4), rr.uniform(-1.6, 1.8), rr.uniform(0.6, 1.2)), (rr.uniform(0.3, 0.8),) * 3, rr.choice([roof, wall, dark]), rot=(rr.uniform(0, 3), rr.uniform(0, 3), 0), bevel=0.05)
        cyl((0, 0, 0.03), 4.0, 0.03, mat('#3a2a1e', 0.95), verts=40)
        return
    # cuerpo
    box((0, 0.3, 1.1), (6.8, 2.8, 2.2), wall, bevel=0.08)
    box((0, 0.3, 0.12), (7.0, 3.0, 0.24), mat('#d8c8a8', 0.8), bevel=0.05)
    # galería de arcos al frente
    box((0, -1.35, 1.95), (6.8, 0.6, 0.5), wall, bevel=0.05)
    for i in range(5):
        x = -2.6 + i * 1.3
        box((x, -1.12, 0.85), (0.8, 0.2, 1.4), dark, bevel=0.0)
        cyl((x, -1.12, 1.55), 0.4, 0.2, dark, rot=(R(90), 0, 0), verts=20)
        box((x - 0.65, -1.45, 0.9), (0.3, 0.3, 1.9), wall, bevel=0.06)
    box((3.25, -1.45, 0.9), (0.3, 0.3, 1.9), wall, bevel=0.06)
    # techo de tejas a dos aguas
    for sgn in (-1, 1):
        o = box((0, 0.3 + sgn * 0.85, 2.62), (7.2, 1.9, 0.18), roof if sgn < 0 else roof2, rot=(R(-sgn * 26), 0, 0), bevel=0.04)
        for k in range(14):
            cyl((-3.4 + k * 0.52, 0.3 + sgn * 0.85, 2.72), 0.11, 1.9, roof2 if sgn < 0 else roof, rot=(R(90 - sgn * 26 * -1) if False else R(90), 0, 0), verts=8) if False else None
    box((0, 0.3, 3.05), (7.2, 0.22, 0.18), roof2, bevel=0.06)
    # tejas como ondas al frente
    for k in range(15):
        cyl((-3.45 + k * 0.49, -0.55, 2.62), 0.12, 1.95, roof2, rot=(R(64), 0, 0), verts=8)
    # campanario (espadaña)
    box((0, -0.6, 3.3), (1.5, 0.5, 2.4), wall, bevel=0.06)
    cyl((0, -0.6, 4.45), 0.75, 0.5, wall, rot=(R(90), 0, 0), verts=24)
    box((0, -0.86, 3.6), (0.6, 0.1, 0.8), dark, bevel=0.0)
    cyl((0, -0.86, 4.0), 0.3, 0.1, dark, rot=(R(90), 0, 0), verts=16)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.25, radius2=0.12, depth=0.45, location=(0, -0.8, 3.65))
    o = bpy.context.object; o.data.materials.append(mat('#d9b44a', 0.3, 0.8))
    box((0, -0.86, 2.15), (6.9, 0.06, 0.12), trim, bevel=0.0)
    # puerta
    box((0, -1.62, 0.7), (0.9, 0.1, 1.3), mat('#7a4a28', 0.6), bevel=0.03)
    flag(0, -0.6, 4.9, side, 2.2, 1.6)
    # macetas y faroles
    for sx in (-1, 1):
        cyl((sx * 3.7, -1.8, 0.3), 0.3, 0.6, mat('#c06a3a', 0.6), r2=0.22, verts=14)
        sphere((sx * 3.7, -1.8, 0.8), (0.45, 0.45, 0.4), mat('#5e9c3c', 0.8))
    if state == 1:
        for i in range(6):
            box((rr.uniform(-3, 3), rr.uniform(-2.2, -1.6), 0.15), (0.4, 0.4, 0.3), rr.choice([roof, wall]), rot=(rr.uniform(0, 3), 0, rr.uniform(0, 3)), bevel=0.05)
        box((1.6, -0.2, 2.9), (1.5, 1.6, 0.5), mat('#2a2018', 0.9), rot=(R(-26), 0, 0), bevel=0.05)  # agujero en el techo

def posta(owner):
    adobe = mat('#d8b48a', 0.9); straw = mat('#e2c370', 0.85); wood = mat('#8a5c34', 0.75)
    cyl((0, 0, 0.02), 2.2, 0.04, mat('#c9a06a', 0.95), verts=28)
    box((0, 0.3, 0.6), (2.2, 1.4, 1.2), adobe, bevel=0.12)
    for sgn in (-1, 1):
        box((0, 0.3 + sgn * 0.45, 1.45), (2.6, 1.1, 0.25), straw, rot=(R(-sgn * 32), 0, 0), bevel=0.1)
    box((0.3, -0.42, 0.5), (0.5, 0.06, 0.9), mat('#5a3a22', 0.6), bevel=0.02)
    box((-0.6, -0.42, 0.75), (0.35, 0.06, 0.3), mat('#3a2a1e', 0.6), bevel=0.02)
    for i in range(7):  # corral
        a = 3.3 + i * 0.35
        x, y = 1.9 + math.cos(a) * 0.9 + 0.9, 0.2 + math.sin(a) * 0.9
    for k in range(5):
        cyl((1.5 + k * 0.3 * 0, -0.9 + k * 0.45, 0.35), 0.06, 0.7, wood, verts=8)
    box((1.5, 0.0, 0.5), (0.06, 1.9, 0.07), wood, bevel=0.01)
    box((1.5, 0.0, 0.25), (0.06, 1.9, 0.07), wood, bevel=0.01)
    cyl((-1.5, -0.6, 0.25), 0.3, 0.5, mat('#9a7a5a', 0.8), verts=14)  # aljibe
    if owner in ('p', 'e'):
        flag(1.1, -0.7, 0.0, owner, 2.6, 1.2)


def gabion(x, y, rr, h=0.7):
    c = cyl((x, y, h / 2), 0.32, h, mat(rr.choice(['#b08a54', '#a07a48', '#c09a60']), 0.85), verts=12, bevel=0.05)
    cyl((x, y, h - 0.02), 0.27, 0.06, mat('#8a6a3a', 0.9), verts=12)

def trinchera(side, seed=4):
    rr = random.Random(seed)
    earth = mat('#a07a4c', 0.95)
    for i in range(9):
        a = R(-60 + i * 15); x, y = math.sin(a) * 2.2, -math.cos(a) * 0.9 + 0.5
        sphere((x, y, 0.1), (0.75, 0.6, 0.45), earth, seg=14)
    for i in range(6):
        a = R(-50 + i * 20); gabion(math.sin(a) * 2.0, -math.cos(a) * 0.8 + 0.25, rr, rr.uniform(0.6, 0.8))
    P = {'skin': '#d9a27a', 'coat': '#25407a' if side == 'p' else '#a8302a', 'trim': '#d8352a' if side == 'p' else '#f2c94c',
         'pants': '#efe8d8', 'hat': 'shako', 'weapon': 'musket', 'belt': '#ffffff', 'plume': '#7fc1f0' if side == 'p' else '#1a1a1a'}
    for sx in (-0.7, 0.8):
        a = empty('s', (sx, 0.75, 0)); a.scale = (0.55, 0.55, 0.55); a.rotation_euler = (0, 0, R(180 + sx * 10))
        soldier(P, side, {'atk': 1}, root=a)
    flag(1.9, 0.7, 0.3, side, 1.4, 0.9)

def bateria(side, seed=6):
    rr = random.Random(seed)
    earth = mat('#a8825a', 0.95)
    box((0, 0.2, 0.25), (3.4, 2.4, 0.5), earth, bevel=0.25)
    for i in range(5):
        gabion(-1.4 + i * 0.7, -0.95, rr, 0.75)
    from figure import cannon
    P = {'skin': '#d9a27a', 'pants': '#efe8d8'}
    c = cannon(P, side, False, 0, 0); c.location = (0, 0.4, 0.5); c.scale = (0.75, 0.75, 0.75)
    for sx in (-1.3, 1.3):
        cyl((sx, 0.9, 0.85), 0.25, 0.6, mat('#7a5230', 0.7), verts=14, bevel=0.04)
    flag(1.5, 1.0, 0.5, side, 1.4, 0.9)

def pulperia(side, seed=8):
    wall = mat('#f4ecdc', 0.85); roof = mat('#cf5a36', 0.6); wood = mat('#7a4a28', 0.6)
    cyl((0, 0, 0.02), 2.0, 0.04, mat('#c9a06a', 0.95), verts=28)
    box((0, 0.3, 0.75), (2.8, 1.8, 1.5), wall, bevel=0.08)
    for sgn in (-1, 1):
        box((0, 0.3 + sgn * 0.55, 1.75), (3.1, 1.3, 0.14), roof, rot=(R(-sgn * 24), 0, 0), bevel=0.04)
    box((-0.5, -0.62, 0.65), (0.6, 0.08, 1.1), wood, bevel=0.03)
    box((0.6, -0.62, 0.95), (0.7, 0.08, 0.6), mat('#3a2a1e', 0.5), bevel=0.02)
    for k in range(4):
        cyl((0.35 + k * 0.17, -0.67, 0.95), 0.025, 0.6, mat('#2a2a2a', 0.4, 0.6), verts=6)
    box((0, -0.68, 1.62), (1.6, 0.06, 0.32), mat('#e2bd4e', 0.5), bevel=0.02)
    box((0, -0.72, 1.62), (1.3, 0.02, 0.08), mat('#5a2a1a', 0.5), bevel=0.0)
    cyl((-1.25, -1.0, 0.35), 0.28, 0.7, mat('#8a5a32', 0.7), verts=14, bevel=0.04)
    box((1.3, -1.05, 0.3), (0.06, 0.06, 0.6), wood); box((1.3, -1.05, 0.55), (1.0, 0.06, 0.06), wood)
    sphere((1.0, 0.95, 1.9), (0.18, 0.18, 0.5), mat('#f2ecdf', 0.9), seg=10)  # humito de la chimenea
    box((1.0, 0.95, 1.6), (0.3, 0.3, 0.7), wall, bevel=0.04)

def camera_sprite(sc, fw, fh, anchor=0.72, scale=2):
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = max(fw, fh) * M.K
    o = bpy.data.objects.new('cam', cam); sc.collection.objects.link(o); sc.camera = o
    e = R(M.ELEV)
    dy_screen = (anchor - 0.5) * fh * M.K
    # objetivo: punto del suelo que queda en el centro del cuadro
    ty = dy_screen / math.sin(e); tz = 0
    # además subir el objetivo verticalmente no altera el suelo; usar desplazamiento en Y del suelo
    d = (0, math.cos(e), -math.sin(e))
    o.location = (0, ty - d[1] * 60, tz - d[2] * 60)
    o.rotation_euler = (R(90 - M.ELEV), 0, 0)
    sc.render.resolution_x = fw * scale; sc.render.resolution_y = fh * scale
    return o

SPRITES = {
    'fort': (96, 128, 0.76), 'cmd': (136, 136, 0.66), 'posta': (72, 72, 0.66),
    'trinchera': (72, 56, 0.62), 'bateria': (64, 64, 0.64), 'pulperia': (64, 72, 0.70),
}

def render_building(kind, side, state, out, scale=2, samples=28):
    sc = reset_scene(64, samples); outline(sc, 1.3)
    if kind == 'fort': fort(side, state)
    elif kind == 'cmd': cmd(side, state)
    elif kind == 'posta': posta(side)
    elif kind == 'trinchera': trinchera(side)
    elif kind == 'bateria': bateria(side)
    elif kind == 'pulperia': pulperia(side)
    k = {'fort': 1.3, 'cmd': 1.15, 'posta': 1.25, 'trinchera': 1.0, 'bateria': 1.0, 'pulperia': 1.05}[kind]
    for o in list(sc.objects):
        if o.parent is None and o.type in ('MESH', 'EMPTY'):
            o.location = (o.location[0] * k, o.location[1] * k, o.location[2] * k); o.scale = (o.scale[0] * k, o.scale[1] * k, o.scale[2] * k)
    fw, fh, an = SPRITES[kind]
    camera_sprite(sc, fw, fh, an, scale)
    sc.render.filepath = out; bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    import time, os
    O = '/home/claude/work/blender/out/builds'; os.makedirs(O, exist_ok=True)
    jobs = [(k, sd, st) for k in ('fort', 'cmd') for sd in ('p', 'e') for st in (0, 1, 2)]
    jobs += [('posta', o, 0) for o in ('p', 'e', 'n')]
    jobs += [(k, sd, 0) for k in ('trinchera', 'bateria', 'pulperia') for sd in ('p', 'e')]
    only = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else None
    for kind, side, st in jobs:
        if only and kind not in only: continue
        t = time.time(); render_building(kind, side, st, f'{O}/{kind}_{side}_{st}.png'); print(kind, side, st, round(time.time() - t, 1), flush=True)
