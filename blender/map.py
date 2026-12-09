"""Campo de batalla 3D de Fortines, renderizado con cámara inclinada.
El suelo se estira en Y por 1/sin(elev) para que la imagen final coincida pixel a pixel
con las coordenadas del juego (360x600)."""
import bpy, bmesh, math, random, sys
import numpy as np
from math import radians as R
sys.path.insert(0, '.')
from toy import mat, sphere, cyl, box, reset_scene, hex2lin

W, H = 360, 600
RT, RB, RY = 282, 318, 300
FORDS = [80, 280]; FW = 46
ELEV = 50
S = 1 / math.sin(R(ELEV))
K = 0.1  # unidades de Blender por pixel del juego

def bx(x): return x * K
def by(y): return -y * K * S

def river_edge(x, top):
    return (RT + math.sin(x * 0.045) * 3 + math.sin(x * 0.17 + 1) * 1.4) if top else (RB + math.sin(x * 0.05 + 2) * 3 + math.sin(x * 0.15) * 1.4)

THEME = {
    'pampa': dict(grass=['#7fae4a', '#93bd52', '#6c9a3e'], dry='#c9b46a', dirt='#c99b62', dirt2='#a87a48', mud='#7a5a3a',
                  water=('#4fb3c8', '#2d8aa8'), tree='ombu', rock='#a9a196', flowers=['#f4e04d', '#ffffff', '#e86a5a']),
    'norte': dict(grass=['#b6a95e', '#c4b56a', '#a0944f'], dry='#d8c27a', dirt='#d4a26a', dirt2='#b07e4c', mud='#8a6440',
                  water=('#5fb0b8', '#3a8a96'), tree='cardon', rock='#b8836a', flowers=['#f2c84b', '#e8744a', '#ffffff']),
    'litoral': dict(grass=['#5fa646', '#72b54e', '#4f923c'], dry='#a8b45a', dirt='#c39a66', dirt2='#9e774a', mud='#6a5236',
                    water=('#4aa8a0', '#2c8078'), tree='palm', rock='#9a948a', flowers=['#ffffff', '#f4e04d', '#d85ab0']),
    'andes': dict(grass=['#98a46a', '#a8b276', '#86915c'], dry='#c2b88a', dirt='#b09a7a', dirt2='#8a7a62', mud='#6e6050',
                  water=('#7cc4dc', '#4a9ab8'), tree='rock', rock='#9a98a0', flowers=['#ffffff', '#c8a8ff', '#f4e04d']),
}

LANES = [[(180, 555), (80, 478), (80, 334), (80, 266), (80, 122), (180, 48)],
         [(180, 555), (280, 478), (280, 334), (280, 266), (280, 122), (180, 48)]]
KEEP_OUT = [(80, 470, 40), (280, 470, 40), (80, 130, 40), (280, 130, 40), (180, 545, 52), (180, 58, 52),
            (180, 378, 26), (180, 222, 26), (80, 356, 40), (280, 244, 40), (280, 356, 40), (80, 244, 40)]

def lane_points():
    pts = []
    for L in LANES:
        seq = [L[0]]
        for i in range(1, len(L) - 1):
            p0 = seq[-1]; c = L[i]
            m = ((L[i][0] + L[i + 1][0]) / 2, (L[i][1] + L[i + 1][1]) / 2) if i < len(L) - 2 else L[i + 1]
            for t in np.linspace(0, 1, 40)[1:]:
                x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * m[0]
                y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * m[1]
                seq.append((x, y))
        pts.append(np.array(seq))
    return pts

def srgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])

def ground(theme, T, rng):
    step = 1.5  # px del juego
    nx, ny = int((W + 40) / step), int((H + 40) / step)
    xs = np.linspace(-20, W + 20, nx); ys = np.linspace(-20, H + 20, ny)
    X, Y = np.meshgrid(xs, ys)
    # ruido suave
    def noise(scale, seed):
        r = np.random.default_rng(seed); g = r.random((int(H / scale) + 4, int(W / scale) + 4))
        from scipy.ndimage import zoom, gaussian_filter
        z = zoom(gaussian_filter(g, 1), (ny / g.shape[0], nx / g.shape[1]), order=3)
        z = z[:ny, :nx]; return (z - z.min()) / (z.max() - z.min() + 1e-9)
    n1 = noise(30, 1); n2 = noise(9, 2); n3 = noise(60, 3)
    g = [srgb(c) for c in T['grass']]
    col = g[0][None, None, :] * (1 - n1[..., None]) + g[1][None, None, :] * n1[..., None]
    col = col * (1 - 0.35 * (n2[..., None] > 0.6)) + g[2] * 0.35 * (n2[..., None] > 0.6)
    dry = srgb(T['dry']); dmask = np.clip((n3 - 0.55) * 3, 0, 1)[..., None] * 0.6
    col = col * (1 - dmask) + dry * dmask
    # caminos
    dist = np.full(X.shape, 1e9)
    for P in lane_points():
        for (ax, ay), (bx_, by_) in zip(P[:-1], P[1:]):
            vx, vy = bx_ - ax, by_ - ay; L2 = vx * vx + vy * vy + 1e-9
            t = np.clip(((X - ax) * vx + (Y - ay) * vy) / L2, 0, 1)
            d = np.hypot(X - (ax + t * vx), Y - (ay + t * vy)); dist = np.minimum(dist, d)
    dirt = srgb(T['dirt']); dirt2 = srgb(T['dirt2'])
    wlane = np.clip((13 - dist) / 6, 0, 1)[..., None]
    rut = np.clip(1 - np.abs(dist - 4.5) / 1.4, 0, 1)[..., None] * 0.45
    dc = dirt * (1 - rut) + dirt2 * rut
    col = col * (1 - wlane) + dc * wlane
    # explanadas de edificios
    for (px, py, r) in KEEP_OUT[:6]:
        d = np.hypot(X - px, (Y - py) * 1.25) * (1 + (n2 - 0.5) * 0.25); m = np.clip((r * 0.8 - d) / 6, 0, 1)[..., None] * 0.7
        col = col * (1 - m) + (dirt * 0.85 + dry * 0.15) * m
    # río: barranca y lecho
    top = RT + np.sin(X * 0.045) * 3 + np.sin(X * 0.17 + 1) * 1.4
    bot = RB + np.sin(X * 0.05 + 2) * 3 + np.sin(X * 0.15) * 1.4
    inside = (Y > top) & (Y < bot)
    dtop = Y - top; dbot = bot - Y
    edge = np.minimum(dtop, dbot)
    Z = np.zeros(X.shape)
    Z[inside] = -np.clip(edge[inside] / 5, 0, 1) * 0.9
    bank = (edge > -7) & (edge < 3)
    mud = srgb(T['mud']); mb = np.clip(1 - np.abs(edge + 2) / 5, 0, 1)[..., None] * bank[..., None] * 0.8
    col = col * (1 - mb) + mud * mb
    # suave relieve general
    Z += (n1 - 0.5) * 0.25 + (n2 - 0.5) * 0.08
    Z[inside] -= 0.1
    # malla
    me = bpy.data.meshes.new('ground')
    verts = np.stack([X.ravel() * K, -Y.ravel() * K * S, Z.ravel() * 1.0], 1)
    ii = np.arange(nx * ny).reshape(ny, nx)
    faces = np.stack([ii[:-1, :-1].ravel(), ii[:-1, 1:].ravel(), ii[1:, 1:].ravel(), ii[1:, :-1].ravel()], 1)
    me.from_pydata(verts.tolist(), [], faces.tolist())
    me.update()
    lin = np.where(col <= 0.04045, col / 12.92, ((col + 0.055) / 1.055) ** 2.4)
    attr = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT')
    rgba = np.concatenate([lin.reshape(-1, 3), np.ones((nx * ny, 1))], 1).astype(np.float32)
    attr.data.foreach_set('color', rgba.ravel())
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('ground', me); bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new('ground'); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    ca = nt.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'col'
    nt.links.new(ca.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.9
    tx = nt.nodes.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = 60
    bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.25
    nt.links.new(tx.outputs['Fac'], bu.inputs['Height']); nt.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    o.data.materials.append(m)
    return dist, X, Y

def water(T):
    me = bpy.data.meshes.new('water'); bm = bmesh.new()
    xs = np.arange(-20, W + 21, 3)
    top = [bm.verts.new((x * K, by(river_edge(x, True) + 1.5), -0.22)) for x in xs]
    bot = [bm.verts.new((x * K, by(river_edge(x, False) - 1.5), -0.22)) for x in xs]
    for i in range(len(xs) - 1):
        bm.faces.new((top[i], top[i + 1], bot[i + 1], bot[i]))
    bm.to_mesh(me); o = bpy.data.objects.new('water', me); bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new('water'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hex2lin(T['water'][0]); b.inputs['Roughness'].default_value = 0.08
    try:
        b.inputs['Coat Weight'].default_value = 0.6
    except Exception:
        pass
    tx = nt.nodes.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = 14; tx.inputs['Detail'].default_value = 4
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.35, 1.0, 1.0)
    tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], tx.inputs['Vector'])
    bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.35
    nt.links.new(tx.outputs['Fac'], bu.inputs['Height']); nt.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = hex2lin(T['water'][1]); cr.color_ramp.elements[1].color = hex2lin(T['water'][0])
    nt.links.new(tx.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    o.data.materials.append(m)

def bridge(x):
    wood = mat('#b07a44', 0.7); dark = mat('#7a5230', 0.7); rope = mat('#d8c08a', 0.8)
    y0 = river_edge(x, True) - 8; y1 = river_edge(x, False) + 8
    n = int((y1 - y0) / 3.2)
    for i in range(n):
        yy = y0 + (i + 0.5) * (y1 - y0) / n
        rr = random.Random(i + x)
        box((bx(x + rr.uniform(-0.6, 0.6)), by(yy), 0.12), ((FW - 4) * K, 2.6 * K * S, 0.12), wood if i % 2 else mat('#c08a50', 0.7), rot=(0, 0, R(rr.uniform(-2, 2))), bevel=0.03)
    for sx in (-1, 1):
        box((bx(x + sx * (FW / 2 - 1)), by((y0 + y1) / 2), 0.25), (0.25, (y1 - y0) * K * S, 0.2), dark, bevel=0.04)
        for yy in np.linspace(y0, y1, 5):
            cyl((bx(x + sx * (FW / 2 - 1)), by(yy), 0.45), 0.13, 0.9, dark, bevel=0.03)
        box((bx(x + sx * (FW / 2 - 1)), by((y0 + y1) / 2), 0.82), (0.12, (y1 - y0) * K * S, 0.1), rope, bevel=0.03)

def ombu(x, y, rr, s=1.0):
    trunk = mat('#7a5a3e', 0.8); leaf = [mat(c, 0.75) for c in ('#4f8a34', '#5e9c3c', '#3f7a2c')]
    cyl((bx(x), by(y), 0.6 * s), 0.55 * s, 1.2 * s, trunk, r2=0.35 * s, bevel=0.05)
    for i in range(7):
        a = rr.uniform(0, 6.28); d = rr.uniform(0, 0.9) * s
        sphere((bx(x) + math.cos(a) * d, by(y) + math.sin(a) * d * 0.8, 1.8 * s + rr.uniform(-0.2, 0.4) * s), (1.0 * s, 1.0 * s, 0.85 * s), leaf[i % 3])

def cardon(x, y, rr, s=1.0):
    g = mat('#5f9a4a', 0.6)
    cyl((bx(x), by(y), 1.1 * s), 0.32 * s, 2.2 * s, g, verts=12, bevel=0.1)
    sphere((bx(x), by(y), 2.2 * s), (0.32 * s, 0.32 * s, 0.3 * s), g)
    for sx in (-1, 1):
        if rr.random() < 0.8:
            h = rr.uniform(0.8, 1.3) * s
            cyl((bx(x) + sx * 0.45 * s, by(y), 0.9 * s), 0.2 * s, 0.3 * s, g, rot=(0, R(90), 0), verts=10)
            cyl((bx(x) + sx * 0.62 * s, by(y), 0.9 * s + h / 2), 0.2 * s, h, g, verts=10, bevel=0.06)
            sphere((bx(x) + sx * 0.62 * s, by(y), 0.9 * s + h), (0.2 * s, 0.2 * s, 0.18 * s), g)

def palm(x, y, rr, s=1.0):
    trunk = mat('#8a6a4a', 0.8); leaf = mat('#4f9a3a', 0.7)
    cyl((bx(x), by(y), 1.5 * s), 0.18 * s, 3.0 * s, trunk, r2=0.13 * s, verts=10)
    for i in range(8):
        a = i * 0.785 + rr.uniform(-0.2, 0.2)
        box((bx(x) + math.cos(a) * 0.7 * s, by(y) + math.sin(a) * 0.7 * s, 2.9 * s), (1.5 * s, 0.35 * s, 0.05), leaf, rot=(0, R(-22), a), bevel=0.02)

def rock(x, y, rr, T, s=1.0):
    sphere((bx(x), by(y), 0.05), (rr.uniform(0.3, 0.6) * s, rr.uniform(0.3, 0.5) * s, rr.uniform(0.2, 0.35) * s), mat(T['rock'], 0.85), seg=10)

def bush(x, y, rr, s=1.0):
    c = mat(rr.choice(['#5e9c3c', '#6aa842', '#4f8a34']), 0.8)
    for i in range(3):
        sphere((bx(x) + rr.uniform(-0.3, 0.3) * s, by(y) + rr.uniform(-0.2, 0.2) * s, 0.25 * s), (0.42 * s, 0.38 * s, 0.32 * s), c, seg=12)

def tufts(T, rr, dist, X, Y, count=1600):
    me = bpy.data.meshes.new('tufts'); bm = bmesh.new()
    cols = []
    n = 0
    while n < count:
        x = rr.uniform(-10, W + 10); y = rr.uniform(-10, H + 10)
        if RT - 8 < y < RB + 8: continue
        ix = min(dist.shape[1] - 1, max(0, int((x + 20) / 1.5))); iy = min(dist.shape[0] - 1, max(0, int((y + 20) / 1.5)))
        if dist[iy, ix] < 14: continue
        if any(math.hypot(x - kx, y - ky) < kr * 0.8 for kx, ky, kr in KEEP_OUT[:6]): continue
        n += 1
        h = rr.uniform(0.25, 0.55)
        for k in range(4):
            a = rr.uniform(0, 6.28); lean = rr.uniform(0.05, 0.2)
            bxx, byy = bx(x) + math.cos(a) * 0.06, by(y) + math.sin(a) * 0.06
            v1 = bm.verts.new((bxx - 0.05 * math.sin(a), byy + 0.05 * math.cos(a), 0))
            v2 = bm.verts.new((bxx + 0.05 * math.sin(a), byy - 0.05 * math.cos(a), 0))
            v3 = bm.verts.new((bxx + math.cos(a) * lean, byy + math.sin(a) * lean, h))
            bm.faces.new((v1, v2, v3))
    bm.to_mesh(me); o = bpy.data.objects.new('tufts', me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat(T['grass'][2], 0.8, sat=1.1))

def flowers(T, rr, dist, count=260):
    for i in range(count):
        x = rr.uniform(0, W); y = rr.uniform(0, H)
        if RT - 8 < y < RB + 8: continue
        ix = min(dist.shape[1] - 1, int((x + 20) / 1.5)); iy = min(dist.shape[0] - 1, int((y + 20) / 1.5))
        if dist[iy, ix] < 16 or any(math.hypot(x - kx, y - ky) < kr for kx, ky, kr in KEEP_OUT): continue
        sphere((bx(x), by(y), 0.08), (0.07, 0.07, 0.05), mat(rr.choice(T['flowers']), 0.6), seg=6)

def reeds(T, rr):
    c = mat('#6a8a3a', 0.7)
    for x in range(0, W, 6):
        if any(abs(x - f) < FW / 2 + 4 for f in FORDS): continue
        for top in (True, False):
            if rr.random() < 0.55:
                y = river_edge(x, top) + (-2 if top else 2)
                for k in range(3):
                    cyl((bx(x + rr.uniform(-2, 2)), by(y + rr.uniform(-1, 1)), 0.25), 0.03, rr.uniform(0.4, 0.8), c, rot=(rr.uniform(-0.2, 0.2), rr.uniform(-0.2, 0.2), 0), verts=5)

def decor(theme, T, rr, dist):
    trees = {'ombu': ombu, 'cardon': cardon, 'palm': palm}.get(T['tree'])
    spots = []
    # bordes
    for y in range(10, H, 26):
        if RT - 14 < y < RB + 14: continue
        for x in (rr.uniform(4, 16), rr.uniform(W - 16, W - 4)):
            spots.append((x, y + rr.uniform(-8, 8)))
    for i in range(30):
        spots.append((rr.uniform(20, W - 20), rr.uniform(20, H - 20)))
    for (x, y) in spots:
        if RT - 14 < y < RB + 14: continue
        if any(math.hypot(x - kx, y - ky) < kr + 8 for kx, ky, kr in KEEP_OUT): continue
        ix = min(dist.shape[1] - 1, max(0, int((x + 20) / 1.5))); iy = min(dist.shape[0] - 1, max(0, int((y + 20) / 1.5)))
        if dist[iy, ix] < 20: continue
        r = rr.random()
        edge = x < 22 or x > W - 22
        if edge and trees and r < 0.35: trees(x, y, rr, rr.uniform(0.7, 1.0))
        elif r < 0.6: bush(x, y, rr, rr.uniform(0.7, 1.2))
        else: rock(x, y, rr, T, rr.uniform(0.6, 1.3))

def build_map(theme='pampa', scale=2, samples=48, out='map.png'):
    T = THEME[theme]
    sc = reset_scene(64, samples)
    rr = random.Random(7); random.seed(7)
    dist, X, Y = ground(theme, T, rr)
    water(T)
    for f in FORDS: bridge(f)
    reeds(T, rr)
    tufts(T, rr, dist, X, Y)
    flowers(T, rr, dist)
    decor(theme, T, rr, dist)
    # cámara inclinada
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = H * K
    o = bpy.data.objects.new('cam', cam); sc.collection.objects.link(o); sc.camera = o
    tgt = (W / 2 * K, by(H / 2), 0)
    d = (0, math.sin(R(90 - ELEV)), -math.cos(R(90 - ELEV)))
    o.location = (tgt[0] - d[0] * 60, tgt[1] - d[1] * 60, tgt[2] - d[2] * 60)
    o.rotation_euler = (R(90 - ELEV), 0, 0)
    sc.render.resolution_x = W * scale; sc.render.resolution_y = H * scale
    sc.render.film_transparent = False
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.7
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    th = sys.argv[-1] if sys.argv[-1] in THEME else 'pampa'
    import time; t = time.time()
    build_map(th, 2, 40, f'/home/claude/work/blender/out/map_{th}.png')
    print('map', th, round(time.time() - t, 1))
