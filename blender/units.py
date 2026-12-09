"""Renderiza las hojas de sprites de todas las tropas (frente y espalda, caminata y ataque)."""
import sys, json, os, time, math
sys.path.insert(0, '.')
import bpy
from math import radians as R
from toy import reset_scene, outline, empty
from figure import soldier, rider_on_horse, cannon, balloon

L = json.load(open('looks.json'))
OUT = '/home/claude/work/blender/out/units'; os.makedirs(OUT, exist_ok=True)
FR = 128; ELEV = 38
KIND = {'canon': 'cannon', 'metralla': 'iron', 'globo': 'balloon'}
CAM = {'foot': (3.2, 1.15), 'mounted': (4.6, 1.5), 'cannon': (3.8, 0.75), 'iron': (3.8, 0.75), 'balloon': (5.0, 2.2)}
WALK = [1.0, 0.35, -1.0, -0.35]

def tweak(k, P):
    P = dict(P); P['skin'] = '#d9a27a'
    if k == 'pardos': P['skin'] = '#8a5636'
    if k == 'juana': P['skin'] = '#d8a07a'; P['long_hair'] = True; P['juana'] = True; P['hair'] = '#1e140e'
    if k == 'boleadores': P['weapon'] = 'bolas'
    if k in ('cabral', 'granaderos', 'patricios', 'blandengues'): P['mustache'] = True
    if k == 'tambor': P['weapon'] = 'drum'
    for key in ('coat', 'trim', 'pants', 'poncho'):
        if P.get(key) == '#555': P[key] = '#4a5a7a'
    return P

def build(k, side, P, walk, atk):
    kind = KIND.get(k) or ('mounted' if P.get('mount') else 'foot')
    if kind == 'foot':
        return soldier(P, side, {'walk': walk, 'atk': atk}), kind
    if kind == 'mounted':
        r, _ = rider_on_horse(P, side, {'walk': walk, 'atk': atk}); return r, kind
    if kind in ('cannon', 'iron'):
        r = cannon(P, side, kind == 'iron', walk, 1 if atk == 2 else 0); r.scale = (1.2, 1.2, 1.2); return r, kind
    return balloon(P, side, walk, 1 if atk else 0), kind

def anchor(kind):
    sc, tz = CAM[kind]
    return 0.5 + tz * math.cos(R(ELEV)) / sc

def render_unit(k, side):
    P = tweak(k, L['troops'][k][side])
    frames = []
    for back in (False, True):
        for i in range(6):
            walk = WALK[i] if i < 4 else 0.0
            atk = 0 if i < 4 else i - 3
            sc = reset_scene(FR, 16); outline(sc, 1.1)
            root, kind = build(k, side, P, walk, atk)
            root.rotation_euler = (0, 0, R(-32 + (180 if back else 0)))
            s, tz = CAM[kind]
            cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = s
            o = bpy.data.objects.new('cam', cam); sc.collection.objects.link(o); sc.camera = o
            e = R(ELEV); o.location = (0, -20 * math.cos(e), tz + 20 * math.sin(e)); o.rotation_euler = (R(90 - ELEV), 0, 0)
            f = f'{OUT}/_{k}_{side}_{int(back)}_{i}.png'; sc.render.filepath = f
            bpy.ops.render.render(write_still=True); frames.append(f)
    return kind

if __name__ == '__main__':
    names = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(L['troops'])
    meta = json.load(open(f'{OUT}/meta.json')) if os.path.exists(f'{OUT}/meta.json') else {}
    for k in names:
        for side in ('p', 'e'):
            t = time.time(); kind = render_unit(k, side)
            meta[k] = {'kind': kind, 'span': CAM[kind][0], 'anchor': round(anchor(kind), 4)}
            print(k, side, kind, round(time.time() - t, 1), flush=True)
        json.dump(meta, open(f'{OUT}/meta.json', 'w'), indent=1)
