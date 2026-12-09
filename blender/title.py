import sys, math
sys.path.insert(0, '.')
import bpy
from math import radians as R
from toy import reset_scene, outline, mat
sc = reset_scene(1024, 48); sc.render.resolution_y = 300
sc.render.use_freestyle = False
f = bpy.data.fonts.load('/home/claude/work/blender/LuckiestGuy.ttf')
cu = bpy.data.curves.new('t', 'FONT'); cu.body = 'FORTINES'; cu.font = f; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
cu.extrude = 0.16; cu.bevel_depth = 0.035; cu.bevel_resolution = 3; cu.size = 1.0; cu.space_character = 1.04
o = bpy.data.objects.new('t', cu); sc.collection.objects.link(o); o.rotation_euler = (R(90), 0, 0)
m = bpy.data.materials.new('gold'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (1.0, 0.68, 0.08, 1); b.inputs['Metallic'].default_value = 0.35; b.inputs['Roughness'].default_value = 0.3; b.inputs['Emission Color'].default_value = (1.0, 0.6, 0.05, 1); b.inputs['Emission Strength'].default_value = 0.25
side = bpy.data.materials.new('side'); side.use_nodes = True; bs = side.node_tree.nodes['Principled BSDF']
bs.inputs['Base Color'].default_value = (0.42, 0.18, 0.05, 1); bs.inputs['Roughness'].default_value = 0.5
o.data.materials.append(m); o.data.materials.append(side)
cu.extrude = 0.16
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 5.6
c = bpy.data.objects.new('c', cam); sc.collection.objects.link(c); sc.camera = c
c.location = (0, -20, 2.1); c.rotation_euler = (R(84), 0, 0)
sc.render.filepath = '/home/claude/work/blender/out/title.png'; bpy.ops.render.render(write_still=True)
