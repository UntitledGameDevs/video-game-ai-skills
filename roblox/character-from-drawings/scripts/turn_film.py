"""Film a model as one slow turn with one fixed camera (character-from-drawings, steps 7, 12 and 18).
Runs INSIDE Blender (it imports bpy), then calls FFmpeg to join the frames into an mp4.

  blender --background <model.blend> --python-exit-code 1 --python turn_film.py -- <out.mp4>
          [--frames 90] [--size 1080] [--clay] [--view-height H] [--aim Z] [--ffmpeg <path>] [--label "text"]

The MODEL turns once round, starting facing the camera; the camera and lights stay put, so every version is lit the
same and two versions can be compared side by side. The camera is orthographic, square-on from the front (-Y), aimed
at --aim studs (default: the middle of the model) and showing --view-height studs top to bottom (default: the model's
height plus 15%). --clay paints every mesh one plain grey so the forms show, not the paint. If the scene has no lights,
a soft key and fill are added. Frames go to <out>-frames/ beside the film; delete them once the film is checked.
--label is drawn on every frame by FFmpeg (needs an FFmpeg built with drawtext; left out if it fails).
"""
import math
import os
import shutil
import subprocess
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if not argv or argv[0] in ('-h', '--help'):
    print(__doc__); sys.exit(2)
OUT = os.path.abspath(argv[0])
opt = dict(frames=90, size=1080, clay=False, view=None, aim=None, ffmpeg=None, label=None)
i = 1
while i < len(argv):
    a = argv[i]
    if a == '--clay':
        opt['clay'] = True; i += 1
    elif a in ('--frames', '--size'):
        opt[a[2:]] = int(argv[i + 1]); i += 2
    elif a == '--view-height':
        opt['view'] = float(argv[i + 1]); i += 2
    elif a == '--aim':
        opt['aim'] = float(argv[i + 1]); i += 2
    elif a in ('--ffmpeg', '--label'):
        opt[a[2:]] = argv[i + 1]; i += 2
    else:
        print(f"don't understand '{a}'"); sys.exit(2)
ffmpeg = opt['ffmpeg'] or shutil.which('ffmpeg')
if not ffmpeg:
    print('no FFmpeg: give --ffmpeg <path> or put it on PATH'); sys.exit(2)
frames_dir = os.path.splitext(OUT)[0] + '-frames'
os.makedirs(frames_dir, exist_ok=True)
os.makedirs(os.path.dirname(OUT) or '.', exist_ok=True)

sc = bpy.context.scene
meshes = [o for o in sc.objects if o.type == 'MESH' and not o.hide_render]
if not meshes:
    print('no visible mesh in the scene'); sys.exit(1)
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector([min(p[k] for p in pts) for k in range(3)]); hi = Vector([max(p[k] for p in pts) for k in range(3)])
centre = (lo + hi) / 2
aim = opt['aim'] if opt['aim'] is not None else centre.z
view = opt['view'] or (hi.z - lo.z) * 1.15

turn = bpy.data.objects.new('turn_pivot', None)
sc.collection.objects.link(turn)
turn.location = (centre.x, centre.y, 0)
bpy.context.view_layer.update()
for ob in list(sc.objects):
    if ob.parent is None and ob is not turn and ob.type not in ('CAMERA', 'LIGHT'):
        mw = ob.matrix_world.copy(); ob.parent = turn; ob.matrix_world = mw

if opt['clay']:
    clay = bpy.data.materials.new('turn_clay'); clay.use_nodes = True
    bsdf = next(n for n in clay.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value = (0.62, 0.62, 0.62, 1); bsdf.inputs['Roughness'].default_value = 0.6
    for o in meshes:
        o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(clay)

cam = bpy.data.objects.new('turn_cam', bpy.data.cameras.new('turn_cam'))
sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = view
cam.location = (centre.x, centre.y - 30, aim)
cam.rotation_euler = (math.radians(90), 0, 0)
cam.data.clip_end = 100
if not any(o.type == 'LIGHT' for o in sc.objects):
    for name, energy, loc in (('turn_key', 600, (-4, -6, aim + 5)), ('turn_fill', 150, (5, -5, aim + 1))):
        L = bpy.data.objects.new(name, bpy.data.lights.new(name, 'AREA')); L.data.energy = energy; L.data.size = 4
        sc.collection.objects.link(L); L.location = Vector(loc) + Vector((centre.x, centre.y, 0))
        L.rotation_euler = (Vector((centre.x, centre.y, aim)) - L.location).to_track_quat('-Z', 'Y').to_euler()
if sc.world is None:
    sc.world = bpy.data.worlds.new('turn_world')
sc.world.use_nodes = True
bg = next((n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND'), None)
if bg:
    bg.inputs[0].default_value = (0.05, 0.06, 0.08, 1)
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE', 'BLENDER_WORKBENCH'):
    if eng in engines:
        try:
            sc.render.engine = eng; break
        except TypeError:
            pass
sc.render.resolution_x = sc.render.resolution_y = opt['size']
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
N = opt['frames']
for f in range(N):
    turn.rotation_euler = (0, 0, 2 * math.pi * f / N)
    sc.render.filepath = os.path.join(frames_dir, f'frame_{f:04d}.png')
    bpy.ops.render.render(write_still=True)
cmd = [ffmpeg, '-y', '-loglevel', 'error', '-framerate', '30', '-i', os.path.join(frames_dir, 'frame_%04d.png')]
enc = ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', OUT]
done = False
if opt['label']:
    text = opt['label'].replace(':', r'\:').replace("'", '')
    done = subprocess.run(cmd + ['-vf', f"drawtext=text='{text}':x=24:y=24:fontsize=40:fontcolor=white"] + enc).returncode == 0
    if not done:
        print('label left out: this FFmpeg has no drawtext')
if not done and subprocess.run(cmd + enc).returncode != 0:
    print('FFmpeg failed'); sys.exit(1)
print('TURN FILM', OUT, f'{N} frames, view {view:.2f} studs, aim {aim:.2f}')
