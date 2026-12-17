"""Flat-colour renders of the hair on its head, for hair_check.py model. Runs INSIDE Blender (it imports bpy).

    blender --background --factory-startup <model.blend> --python hair_masks.py -- <out folder> [Hair] [Head]

Writes front.png, quarter.png, side.png, back.png, right.png and top.png (800 x 800): the hair pure red, the head pure
green, everything else hidden, black background. The cameras are the locked ones (forward -Y, left +X; front 0, left
three-quarter 45, left profile 90, back 180, right profile 270 degrees, top straight down), aimed at the middle of the head, 3.2 head
widths across; head.json beside them records the head width and the span, so a picture pixel converts to studs.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not a:
    print(__doc__)
    sys.exit(2)
out = a[0]
hair_name = a[1] if len(a) > 1 else "Hair"
head_name = a[2] if len(a) > 2 else "Head"
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene


def flat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (*rgb, 1)
    em.inputs[1].default_value = 1.0
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], o.inputs[0])
    return m


red, green = flat("mask_hair", (1, 0, 0)), flat("mask_head", (0, 1, 0))
hair, head = bpy.data.objects[hair_name], bpy.data.objects[head_name]
for o in bpy.data.objects:
    if o.type == "MESH":
        o.hide_render = o not in (hair, head)
for o, m in ((hair, red), (head, green)):
    o.data = o.data.copy()
    o.data.materials.clear()
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.material_index = 0
bb = [head.matrix_world @ Vector(c) for c in head.bound_box]
lo = Vector([min(v[i] for v in bb) for i in range(3)])
hi = Vector([max(v[i] for v in bb) for i in range(3)])
centre, width = (lo + hi) / 2, hi.x - lo.x
w = bpy.data.worlds.new("black")
sc.world = w
w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0, 0, 0, 1)
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "BLENDER_WORKBENCH"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        pass
try:
    sc.eevee.taa_render_samples = 1
except AttributeError:
    pass
sc.render.filter_size = 0.01
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x = sc.render.resolution_y = 800
sc.render.image_settings.file_format = "PNG"
cam = bpy.data.objects.new("maskcam", bpy.data.cameras.new("maskcam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type = "ORTHO"
cam.data.ortho_scale = 3.2 * width
for view, yaw in (("front", 0), ("quarter", 45), ("side", 90), ("back", 180), ("right", 270), ("top", None)):
    if yaw is None:
        cam.location = centre + Vector((0, 0, 20))
        cam.rotation_euler = (0, 0, 0)
    else:
        r = math.radians(yaw)
        off = Vector((math.sin(r), -math.cos(r), 0))
        cam.location = centre + 20 * off
        cam.rotation_euler = (-off).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(out, view + ".png")
    bpy.ops.render.render(write_still=True)
import json
with open(os.path.join(out, "head.json"), "w") as f:
    json.dump(dict(width=width, height=hi.z - lo.z, span=3.2 * width, size=800), f)
print("MASKS", out, "head width", round(width, 4))
