"""Soldados, gauchos y caballos de juguete para Fortines."""
import bpy, math
from math import radians as R
from toy import mat, sphere, cyl, box, empty

SKIN_TONES = ['#e0ac82', '#c98e62', '#b07650', '#8a5a3a']
SIDE = {
    'p': {'cockade': ('#7fc1f0', '#ffffff'), 'flag': ('#7fc1f0', '#ffffff', '#7fc1f0'), 'cloth': '#5fa8e0'},
    'e': {'cockade': ('#d8352a', '#f2c94c'), 'flag': ('#d8352a', '#f2c94c', '#d8352a'), 'cloth': '#c8322a'},
}

def bright(h, k=1.25):
    """Aviva colores apagados del juego original (estilo juguete)."""
    if h is None: return None
    if h.startswith('rgb'):
        v = [int(x) for x in h[h.index('(') + 1:h.index(')')].split(',')[:3]]
    else:
        h = h.lstrip('#'); v = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    g = sum(v) / 3
    v = [min(255, max(0, int(g + (c - g) * k))) for c in v]
    v = [min(255, int(c * 1.08 + 6)) for c in v]
    return '#%02x%02x%02x' % tuple(v)

# ------------------------------------------------------------ partes
def head(root, P, z=1.62):
    skin = mat(P['skin'], 0.6)
    h = sphere((0, 0, z), (0.42, 0.40, 0.40), skin, root)
    black = mat('#1a1410', 0.3)
    for sx in (-1, 1):
        sphere((sx * 0.14, -0.36, z + 0.03), (0.055, 0.03, 0.07), black, root, seg=12)
        sphere((sx * 0.14 - 0.015, -0.385, z + 0.06), (0.016, 0.01, 0.016), mat('#ffffff', 0.2), root, seg=8)
        sphere((sx * 0.25, -0.31, z - 0.08), (0.07, 0.03, 0.045), mat('#e8806a', 0.7), root, seg=10)  # cachetes
    sphere((0, -0.40, z - 0.04), (0.06, 0.05, 0.055), skin, root, seg=12)  # nariz
    if P.get('mustache'):
        box((0, -0.39, z - 0.13), (0.24, 0.05, 0.06), mat('#2a1c12', 0.8), parent=root, bevel=0.02)
    # orejas y pelo
    for sx in (-1, 1):
        sphere((sx * 0.41, 0, z - 0.02), (0.06, 0.07, 0.09), skin, root, seg=10)
    hair = P.get('hair') if isinstance(P.get('hair'), str) else '#2a1c12'
    sphere((0, 0.08, z + 0.05), (0.43, 0.38, 0.36), mat(hair, 0.85), root)
    if P.get('long_hair'):
        sphere((0, 0.22, z - 0.25), (0.36, 0.22, 0.42), mat(hair, 0.85), root)
        sphere((0, 0.30, z - 0.62), (0.12, 0.12, 0.22), mat(hair, 0.85), root)
    return h

def hat(root, P, side, z=1.62):
    kind = P.get('hat', 'shako')
    top = z + 0.30
    hc = P.get('hatC')
    if isinstance(hc, list): hc = hc[0]
    ck = SIDE[side]['cockade']
    def cockade(y, zz, s=0.09):
        cyl((0, y, zz), s, 0.03, mat(ck[0], 0.4), rot=(R(90), 0, 0), parent=root)
        cyl((0, y - 0.016, zz), s * 0.55, 0.03, mat(ck[1], 0.4), rot=(R(90), 0, 0), parent=root)
    if kind in ('tallshako', 'shako', 'morrion'):
        hh = {'tallshako': 0.62, 'shako': 0.42, 'morrion': 0.56}[kind]
        col = '#1d1a1e' if kind != 'morrion' else '#1a1a22'
        cyl((0, 0, top + hh / 2), 0.33, hh, mat(col, 0.45), r2=0.36 if kind != 'morrion' else 0.30, parent=root, bevel=0.03)
        cyl((0, 0, top + 0.03), 0.345, 0.07, mat(bright(P.get('trim', '#c23a2c')), 0.5), parent=root)
        cyl((0, 0, top + hh - 0.06), 0.365 if kind != 'morrion' else 0.305, 0.06, mat('#d9b44a', 0.3, 0.7), parent=root)
        box((0, -0.32, top + 0.02), (0.42, 0.18, 0.04), mat('#141218', 0.3), rot=(R(-18), 0, 0), parent=root, bevel=0.02)
        cockade(-0.36, top + hh * 0.62)
        pl = bright(P.get('plume', '#ffffff'))
        if kind == 'morrion':
            sphere((0.26, -0.05, top + hh + 0.12), (0.09, 0.09, 0.30), mat(pl, 0.8), root)
        else:
            sphere((0, -0.12, top + hh + 0.14), (0.10, 0.10, 0.20), mat(pl, 0.8), root)
    elif kind == 'bicorne':
        b = sphere((0, 0, top + 0.12), (0.62, 0.20, 0.26), mat('#1c1a1e', 0.5), root)
        cyl((0, 0, top), 0.30, 0.10, mat('#1c1a1e', 0.5), parent=root)
        cockade(-0.20, top + 0.18, 0.08)
        box((0, -0.2, top + 0.30), (1.0, 0.02, 0.04), mat('#d9b44a', 0.3, 0.7), parent=root, bevel=0.01)
    elif kind == 'gaucho':
        c = bright(hc or '#5a4028', 1.1)
        cyl((0, 0, top - 0.02), 0.52, 0.05, mat(c, 0.75), parent=root, bevel=0.02)
        cyl((0, 0, top + 0.12), 0.30, 0.26, mat(c, 0.75), r2=0.27, parent=root, bevel=0.03)
        band = P.get('band') or ('#7fc1f0' if side == 'p' else '#d8352a')
        cyl((0, 0, top + 0.03), 0.31, 0.06, mat(band, 0.5), parent=root)
    elif kind == 'kerchief':
        hc2 = P.get('hatC') if isinstance(P.get('hatC'), list) else ['#e8dcc0', '#c23a2c']
        sphere((0, 0.03, z + 0.12), (0.45, 0.43, 0.36), mat(bright(hc2[1]), 0.7), root)
        box((0.12, 0.42, z + 0.05), (0.14, 0.18, 0.05), mat(bright(hc2[1]), 0.7), rot=(R(30), 0, R(20)), parent=root)
    elif kind == 'helmet':
        sphere((0, 0, top - 0.02), (0.44, 0.44, 0.34), mat('#c9c9cf', 0.25, 0.8), root)
        box((0, 0, top + 0.28), (0.06, 0.6, 0.14), mat(bright(P.get('plume', '#c23a2c')), 0.7), parent=root)
    elif kind == 'beret':
        sphere((0.06, 0, top - 0.03), (0.47, 0.45, 0.14), mat(bright(hc or '#c23a2c'), 0.8), root)
    elif kind == 'tophat':
        cyl((0, 0, top - 0.02), 0.5, 0.05, mat('#1c1a1e', 0.5), parent=root)
        cyl((0, 0, top + 0.25), 0.30, 0.5, mat('#1c1a1e', 0.5), parent=root, bevel=0.03)
    elif kind == 'cap':
        c = bright(hc or '#e8e2d0', 1.0)
        cyl((0, 0, top + 0.06), 0.36, 0.18, mat(c, 0.6), r2=0.40, parent=root, bevel=0.03)
        cyl((0, 0, top - 0.02), 0.37, 0.06, mat(bright(P.get('trim') or '#2a3d6b'), 0.5), parent=root)
        box((0, -0.34, top - 0.04), (0.36, 0.16, 0.03), mat('#141218', 0.3), rot=(R(-12), 0, 0), parent=root, bevel=0.01)
    elif kind == 'plume':
        b = sphere((0, 0.02, top + 0.06), (0.50, 0.40, 0.20), mat('#1c1a1e', 0.5), root)
        cockade(-0.30, top + 0.12, 0.08)
        sphere((0.18, 0.05, top + 0.34), (0.10, 0.10, 0.30), mat(bright(P.get('plume', '#c23a2c')), 0.8), root)
    elif kind == 'vincha':
        cyl((0, 0, z + 0.18), 0.43, 0.09, mat(bright(hc or '#c23a2c'), 0.7), parent=root)

def weapon(hand, P, side, kind=None):
    kind = kind or P.get('weapon', 'none')
    wood = mat('#6b4428', 0.6); steel = mat('#d8dce2', 0.2, 0.9); gold = mat('#d9b44a', 0.3, 0.8)
    if kind in ('musket', 'bayonet', 'rifle'):
        cyl((0, -0.05, 0.05), 0.07, 1.3, wood, parent=hand, verts=12)
        cyl((0, -0.05, 0.70), 0.03, 0.25, steel, parent=hand, verts=10)
        if kind == 'bayonet':
            cyl((0, -0.05, 0.98), 0.03, 0.32, steel, r2=0.002, parent=hand, verts=8)
    elif kind in ('saber', 'sword'):
        box((0, -0.03, 0.45), (0.09, 0.03, 0.8), steel, parent=hand, bevel=0.012)
        box((0, -0.03, 0.06), (0.18, 0.06, 0.04), gold, parent=hand, bevel=0.01)
    elif kind in ('lance', 'pike', 'tacuara'):
        L = 2.3 if kind == 'lance' else 1.9
        cyl((0, -0.03, L * 0.35), 0.055, L, wood, parent=hand, verts=10)
        cyl((0, -0.03, L * 0.85 + 0.1), 0.05, 0.22, steel, r2=0.002, parent=hand, verts=8)
        if kind == 'lance':
            fl = SIDE[side]['flag']
            box((0.14, -0.03, L * 0.78), (0.26, 0.015, 0.09), mat(fl[0], 0.6), parent=hand, bevel=0.005)
            box((0.14, -0.03, L * 0.78 - 0.09), (0.26, 0.015, 0.09), mat(fl[1], 0.6), parent=hand, bevel=0.005)
    elif kind == 'knife':
        box((0, -0.03, 0.2), (0.05, 0.02, 0.3), steel, parent=hand, bevel=0.01)
    elif kind == 'bolas':
        for a in range(3):
            ang = R(a * 120)
            px, pz = 0.3 * math.cos(ang), 0.5 + 0.3 * math.sin(ang)
            sphere((px, -0.05, pz), (0.12, 0.12, 0.12), mat('#8a6a4a', 0.7), hand, seg=10)
            cyl((px / 2, -0.05, (pz + 0.1) / 2), 0.015, math.hypot(px, pz - 0.1), mat('#d8c08a', 0.8), rot=(0, math.atan2(px, pz - 0.1), 0), parent=hand, verts=5)
    elif kind == 'whiteflag':
        cyl((0, -0.03, 0.75), 0.04, 1.9, wood, parent=hand, verts=10)
        sphere((0, -0.03, 1.72), (0.07, 0.07, 0.07), mat('#d9b44a', 0.3, 0.7), hand, seg=10)
        white = mat('#f7f5ef', 0.7)
        for i in range(4):
            box((0.12 + i * 0.22, -0.03 + 0.07 * math.sin(i * 2.1), 1.40 - 0.03 * i), (0.24, 0.035, 0.62 - 0.04 * i), white, rot=(0, 0, R(-28 * math.cos(i * 2.1))), parent=hand, bevel=0.012)
    elif kind == 'drum':
        cyl((0, -0.05, 0.12), 0.035, 0.42, wood, rot=(R(30), 0, 0), parent=hand, verts=8)
        sphere((0, -0.16, 0.32), (0.06, 0.06, 0.06), mat('#efe6cf', 0.6), hand, seg=8)
    elif kind == 'flag':
        cyl((0, -0.03, 0.8), 0.03, 2.0, wood, parent=hand, verts=10)
        fl = SIDE[side]['flag']
        for i, c in enumerate(fl):
            box((0.32, -0.03, 1.55 - i * 0.16), (0.6, 0.02, 0.16), mat(c, 0.6), parent=hand, bevel=0.005)

def limb(root, pivot_loc, length, r, m, end_m=None, end_r=None, parent=None):
    pv = empty('pv', pivot_loc, parent or root)
    cyl((0, 0, -length / 2), r, length, m, parent=pv, verts=16, bevel=0.02)
    if end_m is not None:
        sphere((0, 0, -length), (end_r, end_r, end_r), end_m, pv, seg=14)
    return pv

# ------------------------------------------------------------ muñequito
def soldier(P, side, pose=None, root=None, seated=False):
    """P: paleta del juego (lookFor). pose: dict(walk=-1..1, atk=0/1/2)."""
    pose = pose or {}
    root = root or empty('root')
    coat = bright(P.get('coat') or '#3a4a6a'); trim = bright(P.get('trim') or '#c23a2c')
    pants = bright(P.get('pants') or '#e8e0cc', 1.05); boots = '#2a1d14'
    belt = P.get('belt'); poncho = bright(P.get('poncho')); sash = P.get('sash')
    uniform = not P.get('poncho') and not P.get('civil')
    w = pose.get('walk', 0.0); atk = pose.get('atk', 0)
    # piernas
    for sx in (-1, 1):
        if seated:
            pv = empty('leg', (sx * 0.18, 0, 0.62), root)
            pv.rotation_euler = (R(-70), R(sx * 35), 0)
        else:
            pv = empty('leg', (sx * 0.15, 0, 0.62), root)
            pv.rotation_euler = (R(28 * w * sx), 0, 0)
        cyl((0, 0, -0.24), 0.125, 0.40, mat(pants, 0.6), parent=pv, verts=16, bevel=0.02)
        box((0, -0.05, -0.48), (0.22, 0.32, 0.16), mat(boots, 0.35), parent=pv, bevel=0.07)
    # torso
    tz = 0.95
    t = sphere((0, 0, tz), (0.38, 0.32, 0.44), mat(coat if not poncho else bright(P.get('coat') or '#e2dac6'), 0.55), root)
    if uniform:
        # faldón y vivos
        cyl((0, 0.02, tz - 0.32), 0.37, 0.18, mat(coat, 0.55), r2=0.40, parent=root, bevel=0.02)
        box((0, -0.31, tz + 0.02), (0.14, 0.04, 0.60), mat(trim, 0.5), parent=root, bevel=0.02)
        for i in range(3):
            sphere((0, -0.335, tz + 0.2 - i * 0.18), (0.035, 0.02, 0.035), mat('#e8c75a', 0.25, 0.8), root, seg=10)
        cyl((0, 0, tz + 0.40), 0.20, 0.08, mat(trim, 0.5), parent=root)  # cuello
        if belt:
            b = bright(belt, 1.0)
            for sgn in (-1, 1):
                box((0, -0.29, tz + 0.02), (0.07, 0.03, 0.85), mat(b, 0.5), rot=(0, R(sgn * 34), 0), parent=root, bevel=0.01)
        for sx in (-1, 1):  # charreteras
            sphere((sx * 0.36, 0, tz + 0.32), (0.13, 0.13, 0.06), mat('#e2bd4e', 0.3, 0.6), root, seg=12)
    elif poncho:
        cyl((0, 0, tz + 0.05), 0.56, 0.62, mat(poncho, 0.85), r2=0.20, parent=root, verts=28, bevel=0.03)
        cyl((0, 0, tz - 0.20), 0.49, 0.06, mat(bright(P.get('trim') or '#e8dcc0', 1.0), 0.8), parent=root, verts=28)
        cyl((0, 0, tz + 0.08), 0.36, 0.05, mat(bright(P.get('trim') or '#e8dcc0', 1.0), 0.8), parent=root, verts=28)
        if sash:
            cyl((0, 0, tz - 0.36), 0.36, 0.08, mat(bright(sash, 1.0), 0.7), parent=root)
    else:  # civil
        if belt or sash:
            cyl((0, 0, tz - 0.12), 0.375, 0.09, mat(bright(sash or belt, 1.0), 0.6), parent=root)
        box((0, -0.30, tz + 0.18), (0.18, 0.05, 0.22), mat(bright(P.get('trim') or '#b5332a'), 0.7), rot=(R(10), 0, 0), parent=root, bevel=0.03)
    # brazos
    sleeve = poncho or coat
    arm_cols = (mat(sleeve, 0.6), mat(P['skin'], 0.6))
    arms = {}
    for sx in (-1, 1):
        pv = limb(root, (sx * 0.40, 0, tz + 0.27), 0.42, 0.10, arm_cols[0], arm_cols[1], 0.11)
        pv.rotation_euler = (R(-22 * w * sx), R(sx * 12), 0)
        if uniform:
            cyl((0, 0, -0.36), 0.115, 0.07, mat(trim, 0.5), parent=pv, verts=14)
        arms[sx] = pv
    # mano derecha (x=+1 en pantalla, que es la izquierda del muñeco que nos mira) con arma
    ra = arms[1]
    hand = empty('hand', (0, 0, -0.45), ra)
    wk = P.get('weapon')
    if wk == 'musketShoulder': wk = 'musket'; P = dict(P); P['weapon'] = 'musket'
    if wk in ('musket', 'bayonet', 'rifle'):
        hand.rotation_euler = (R(-5), R(-12), 0)
    gun = wk in ('musket', 'bayonet', 'rifle')
    if atk == 1:
        if gun:
            ra.rotation_euler = (R(-80), R(8), 0); arms[-1].rotation_euler = (R(-75), R(-35), 0); hand.rotation_euler = (R(175), 0, 0)
        else:
            ra.rotation_euler = (R(-160), R(10), 0); hand.rotation_euler = (R(200), 0, 0)
    elif atk == 4:
        arms[-1].rotation_euler = (R(-12), R(148), 0)
        ra.rotation_euler = (R(-50), R(-40), 0)
    elif atk == 3:
        ra.rotation_euler = (R(-12), R(-148), 0); hand.rotation_euler = (R(172), R(0), 0)
        arms[-1].rotation_euler = (R(-35), R(25), 0)
    elif atk == 2:
        if gun:
            ra.rotation_euler = (R(-84), R(8), 0); arms[-1].rotation_euler = (R(-79), R(-35), 0); hand.rotation_euler = (R(178), 0, 0)
        else:
            ra.rotation_euler = (R(-75), R(4), 0); hand.rotation_euler = (R(120), 0, 0)
    if wk == 'drum':
        d = cyl((-0.05, -0.42, tz - 0.25), 0.30, 0.34, mat(bright(P.get('coat') or '#c23a2c'), 0.5), parent=root, verts=24, bevel=0.03)
        cyl((-0.05, -0.42, tz - 0.07), 0.31, 0.04, mat('#f4efe2', 0.6), parent=root, verts=24)
        cyl((-0.05, -0.42, tz - 0.25), 0.305, 0.14, mat('#d9b44a', 0.35, 0.6), parent=root, verts=24)
        if atk:
            ra.rotation_euler = (R(-55 if atk == 1 else -25), R(30), 0); arms[-1].rotation_euler = (R(-25 if atk == 1 else -55), R(-30), 0)
        else:
            ra.rotation_euler = (R(-35), R(25), 0); arms[-1].rotation_euler = (R(-35), R(-25), 0)
    if P.get('juana'):
        cyl((0, 0.02, tz - 0.38), 0.40, 0.38, mat(bright(P.get('coat') or '#2a3d6b'), 0.6), r2=0.30, parent=root, bevel=0.03)
    weapon(hand, P, side)
    head(root, P)
    hat(root, P, side)
    return root

# ------------------------------------------------------------ caballo
def horse(color, side, walk=0.0, root=None):
    root = root or empty('horse')
    m = mat(bright(color, 1.15), 0.55); dark = mat('#2a1c14', 0.6); hoof = mat('#1a1410', 0.4)
    sphere((0, 0.05, 0.98), (0.46, 0.92, 0.48), m, root)
    # cuello y cabeza hacia -Y (mira al frente)
    neck = cyl((0, -0.72, 1.45), 0.22, 0.75, m, rot=(R(-35), 0, 0), parent=root, r2=0.18, bevel=0.03)
    sphere((0, -1.02, 1.78), (0.21, 0.42, 0.22), m, root)
    sphere((0, -1.36, 1.70), (0.17, 0.16, 0.16), mat(bright(color, 1.0), 0.6), root)
    for sx in (-1, 1):
        sphere((sx * 0.13, -0.92, 2.00), (0.05, 0.05, 0.12), m, root, seg=10)
        sphere((sx * 0.16, -1.18, 1.86), (0.035, 0.03, 0.04), mat('#111111', 0.2), root, seg=8)
    box((0, -0.62, 1.70), (0.08, 0.55, 0.36), dark, rot=(R(-35), 0, 0), parent=root, bevel=0.04)  # crin
    sphere((0, 0.98, 1.12), (0.12, 0.25, 0.42), dark, root)  # cola
    # montura y mandil con color del bando
    box((0, 0.02, 1.48), (0.56, 0.62, 0.08), mat(SIDE[side]['cloth'], 0.6), parent=root, bevel=0.04)
    box((0, 0.0, 1.55), (0.40, 0.44, 0.10), mat('#5a3420', 0.5), parent=root, bevel=0.05)
    for (sx, sy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        pv = empty('hleg', (sx * 0.25, sy * 0.55, 0.80), root)
        ph = 1 if (sx * sy) > 0 else -1
        pv.rotation_euler = (R(30 * walk * ph), 0, 0)
        cyl((0, 0, -0.30), 0.14, 0.56, m, parent=pv, verts=14, r2=0.11, bevel=0.02)
        cyl((0, 0, -0.62), 0.13, 0.14, hoof, parent=pv, verts=14)
    return root

def rider_on_horse(P, side, pose=None):
    pose = pose or {}
    hr = horse(P.get('mount') or '#6b4428', side, pose.get('walk', 0))
    hr.scale = (0.85, 0.85, 0.85)
    r = empty('rider', (0, 0.0, 1.15), hr); r.scale = (1/0.85*1.0,)*3
    soldier(P, side, {'walk': 0, 'atk': pose.get('atk', 0)}, root=r, seated=True)
    return hr, r


def cannon(P, side, iron=False, walk=0.0, fire=0, root=None):
    root = root or empty('cannon')
    wood = mat('#8a5a32', 0.7); dark = mat('#2a2a30', 0.35, 0.6 if iron else 0.2)
    bronze = mat('#c9953a', 0.3, 0.85)
    rec = -0.25 if fire == 1 else 0
    cr = empty('carriage', (0, -rec, 0), root)
    box((0, 0.35, 0.55), (0.55, 1.6, 0.22), wood, rot=(R(-12), 0, 0), parent=cr, bevel=0.05)
    for sx in (-1, 1):
        w = empty('wheel', (sx * 0.48, 0.0, 0.5), cr); w.rotation_euler = (R(walk * 60), 0, 0)
        cyl((0, 0, 0), 0.5, 0.1, wood, rot=(0, R(90), 0), parent=w, verts=24, bevel=0.02)
        cyl((0, 0, 0), 0.52, 0.06, mat('#3a3a3a', 0.4, 0.6), rot=(0, R(90), 0), parent=w, verts=24)
        for k in range(4):
            box((0, 0, 0), (0.06, 0.06, 0.9), wood, rot=(R(k * 45), 0, 0), parent=w, bevel=0.0)
        cyl((0, 0, 0), 0.1, 0.16, mat('#3a3a3a', 0.4, 0.6), rot=(0, R(90), 0), parent=w, verts=12)
    L = 1.2 if iron else 1.6; r1 = 0.26 if iron else 0.21
    cyl((0, -0.35, 0.82), r1, L, dark if iron else bronze, r2=r1 * (1.25 if iron else 0.8), rot=(R(-82), 0, 0), parent=cr, bevel=0.03)
    cyl((0, -0.35 - L * 0.49, 0.82 + L * 0.07), r1 * 1.15, 0.1, dark if iron else bronze, rot=(R(-82), 0, 0), parent=cr)
    sphere((0, 0.32, 0.78), (r1 * 1.2, r1 * 1.2, r1 * 1.2), dark if iron else bronze, cr)
    # artilleros
    Pc = dict(P); Pc['hat'] = 'cap' if not iron else 'shako'; Pc['weapon'] = 'none'
    Pc['coat'] = '#25407a' if side == 'p' else '#a8302a'; Pc['trim'] = '#d8352a' if side == 'p' else '#f2c94c'; Pc['belt'] = '#ffffff'
    Pc['hatC'] = '#25407a' if side == 'p' else '#a8302a'
    for i, sx in enumerate((-1, 1)):
        a = empty('crew', (sx * 0.85, 0.75, 0), root); a.scale = (0.62, 0.62, 0.62)
        soldier(Pc, side, {'walk': walk * sx}, root=a)
    if fire == 1:
        for k in range(5):
            sphere((0.1 * k - 0.2, -1.5 - k * 0.15, 0.9 + k * 0.1), (0.3 + k * 0.05,) * 3, mat('#f2ecdf', 0.9), root, seg=10)
        sphere((0, -1.3, 0.85), (0.22, 0.3, 0.22), mat('#ffb84a', 0.5, emit=6), root, seg=12)
    return root

def balloon(P, side, bob=0.0, drop=0, root=None):
    root = root or empty('globo')
    cols = SIDE[side]['flag']
    z0 = 1.2 + bob * 0.1
    for i in range(8):  # gajos de colores
        a = i * 0.785
        o = sphere((math.cos(a) * 0.02, math.sin(a) * 0.02, z0 + 1.75), (1.1, 1.1, 1.35), mat(cols[i % 2], 0.55), root, seg=24)
        if i: o.hide_render = True
    # franjas
    for k, zz in enumerate((1.2, 2.3)):
        cyl((0, 0, z0 + zz), 1.0 if k == 0 else 1.02, 0.18, mat(cols[1 - k % 2], 0.55), parent=root, verts=28)
    cyl((0, 0, z0 + 0.55), 0.55, 0.5, mat(cols[0], 0.55), r2=0.25, parent=root, verts=24)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl((sx * 0.35, sy * 0.35, z0 + 0.1), 0.02, 0.8, mat('#d8c08a', 0.8), parent=root, verts=6)
    box((0, 0, z0 - 0.35), (0.85, 0.85, 0.5), mat('#b07a44', 0.75), parent=root, bevel=0.08)
    box((0, 0, z0 - 0.12), (0.92, 0.92, 0.08), mat('#8a5a32', 0.75), parent=root, bevel=0.03)
    Pc = dict(P); Pc['hat'] = 'bicorne'; Pc['weapon'] = 'none'; Pc['coat'] = '#25407a' if side == 'p' else '#a8302a'
    Pc['trim'] = '#d8352a' if side == 'p' else '#f2c94c'
    a = empty('pilot', (0, 0, z0 - 0.75), root); a.scale = (0.5, 0.5, 0.5)
    soldier(Pc, side, {'atk': 1 if drop else 0}, root=a)
    if drop:
        sphere((0.25, -0.35, z0 - 0.95), (0.16, 0.16, 0.16), mat('#222222', 0.3, 0.6), root, seg=12)
    sphere((0, 0, 0.02), (0.9, 0.9, 0.01), mat('#000000', 1.0), root, seg=16).hide_render = True
    return root
