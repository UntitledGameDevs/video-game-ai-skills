"""Build one carved body block from a MUSCLE LIST, the clay way (character-from-drawings, step 9).
Runs INSIDE Blender (it imports bpy); never with a plain Python.

Why: an earlier run wrote arms as height formulas (sums of soft bumps, about 40 hand-tuned numbers a part). Every
muscle rose gently with no edge, so the faces looked flat with scratchy grooves even where the height was right, and
form_match failed (front 0.47, three-quarter 0.36). Here each muscle is a real rounded 3D shape (an ellipsoid) sunk
into the block's face, and everything is merged like clay (voxel remesh): each muscle is round and a crisp crease
forms wherever two meet, as in the drawings. You edit a readable list (which muscle, where, how big, how high), never
a formula.

Run (Blender 5, background; use absolute paths):
  blender --background --factory-startup --python-exit-code 1 --python clay_muscles.py -- <muscles.json> <outdir>
Writes into <outdir>: <part>.blend (the part at its triangle budget, and <part>_high, the full-detail build, hidden
in renders), clay-<view>.png for front, side (the left profile), back and right, plus clay-quarter.png as a reference
(1024 px tall, the drawing's light, skin and background, ready for clay_compare.py), and build.json (triangles,
warnings). Exit 1 on a bad list.

The list (JSON):
{
  "part": "UpperArm",                 # the left one; the right is its mirror (step 5)
  "size": [1.0, 1.0, 1.63],           # width (X), depth (Y), height (Z) in studs, from sizes.json
  "contacts": ["-X:0-0.35"],          # optional: contact areas kept flat (the part map's form; joint ends always are)
  "bevel": 0.06,                      # the block's rounded edge
  "tris": 3500,                       # the triangle budget after merging
  "skin": [0.92, 0.36, 0.13],         # optional, linear RGB; set it from the brief's hex (the default is a warm skin)
  "faces": {                          # front (-Y), back (+Y), side (outer, +X for a left limb), inner (-X)
    "front": [
      {"name": "shoulder dome", "u": -0.12, "v": 0.25, "w": 0.95, "h": 0.33, "turn": -8, "height": 0.14},
      ...
    ]
  }
}
Each muscle is placed AS THE FACE'S DRAWING SHOWS IT: u from -1 (picture left) to +1 (picture right), v from 0 (top)
to 1 (bottom); w and h are its half-width and half-height in those units (w 0.5 spans half the face); turn tilts it
clockwise in degrees as seen in the drawing; height is how far it stands out of the face, in block widths (the body
style's carve, 0.08 to 0.15). Optional "sink" (studs, default 0.06): deeper gives a flatter, wider-based mass.
With a top-level "blend" (studs) the list is built the blended way: smooth union, a slimmer "core", corner faces
(front_outer, back_outer, front_inner, back_inner) and per-pad "taper" (see references/clay-muscles.md).
Rules the tool keeps: the joint ends (top and bottom) stay flat; a muscle whose footprint runs past the face's side
edge is reported (it would bulge round the corner); muscles must touch or overlap, or a flat floor shows between.
"""
import bpy, sys, os, json, math
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
if len(argv) < 2:
    print('usage: ... -- <muscles.json> <outdir>'); sys.exit(1)
spec = json.load(open(argv[0])); out = os.path.abspath(argv[1]); os.makedirs(out, exist_ok=True)   # absolute: Blender reads a bare relative path from the drive root
part = spec['part']; w, d, h = spec['size']; half = Vector((w / 2, d / 2, h / 2))
BEV = spec.get('bevel', 0.06); TRIS = spec.get('tris', 3500)
SKIN = spec.get('skin', [0.92, 0.36, 0.13]); BG = (0.060, 0.105, 0.180)   # the drawings' blue-grey, linear
FACES = {'front': (1, -1, 0, 1), 'back': (1, 1, 0, -1), 'side': (0, 1, 1, 1), 'inner': (0, -1, 1, -1)}
warn = []
CORNERS = {'front_outer': (1, -1), 'back_outer': (1, 1), 'front_inner': (-1, -1), 'back_inner': (-1, 1)}   # (x, y) signs
BLEND = 'blend' in spec        # the blended build: kept, but it melted masses together when tried; build the plain way
bad = [k for k in spec.get('faces', {}) if k not in FACES and not (BLEND and k in CORNERS)]
if bad:
    print('BAD LIST: unknown faces', bad, '- use', list(FACES), '(and', list(CORNERS), 'with "blend")'); sys.exit(1)
if not BLEND and any(k in spec for k in ('core', 'taper')) or not BLEND and any('taper' in m or 'blend' in m for ms in spec.get('faces', {}).values() for m in ms):
    print('BAD LIST: core, taper and per-pad blend need the blended build: add "blend" (studs) to the list'); sys.exit(1)

def blended_build():
    """Every shape a signed distance (negative inside), joined by a smooth union of width "blend" studs, the surface
    taken with OpenVDB (bundled in Blender): masses flow into each other and round the corners instead of meeting in
    a sharp crease. Adds: corner pads (faces front_outer, back_outer, front_inner, back_inner: one mass across a
    vertical corner), a slimmer core ("core": {"scale": [sx, sy], "edge": r, "end": r}; a contact side keeps its
    plane), "taper" per pad (+ wider at the top), "blend" per pad."""
    import numpy as np, openvdb as vdb, tempfile
    V = spec.get('voxel', 0.010)
    core = spec.get('core', {}); sx, sy = core.get('scale', [1, 1]); RE = core.get('edge', BEV); REND = core.get('end', BEV)
    sides = {c.split(':')[0] for c in spec.get('contacts', [])}
    x0 = -half.x if '-X' in sides else -half.x * sx; x1 = half.x if '+X' in sides else half.x * sx
    y0 = -half.y if '-Y' in sides else -half.y * sy; y1 = half.y if '+Y' in sides else half.y * sy
    cc = np.array([(x0 + x1) / 2, (y0 + y1) / 2]); hs = np.array([(x1 - x0) / 2, (y1 - y0) / 2])
    lo = np.array([-half.x * 1.7, -half.y * 1.7, -half.z - 2 * V]); n = np.ceil((-2 * lo) / V).astype(int) + 1
    i0 = np.round(lo / V).astype(int)
    gx, gy, gz = [(i0[k] + np.arange(n[k])) * V for k in range(3)]
    X, Y, Z = np.meshgrid(gx, gy, gz, indexing='ij'); P = np.stack([X, Y, Z], -1).astype(np.float32); del X, Y, Z
    q = np.abs(P[..., :2] - cc) - (hs - RE)                                    # the core: rounded in plan, ends rounded
    d2 = np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - RE
    w2 = np.stack([d2 + REND, np.abs(P[..., 2]) - half.z + REND], -1)
    field = np.minimum(w2.max(-1), 0) + np.linalg.norm(np.maximum(w2, 0), axis=-1) - REND
    def smin(a, b, k):
        if k <= 0:
            return np.minimum(a, b)
        hh = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
        return b * (1 - hh) + a * hh - k * hh * (1 - hh)
    unit = (hs[0] + hs[1]) / 2                                                 # a corner's u unit: half a face
    for key, muscles in spec.get('faces', {}).items():
        if key in CORNERS:
            gxs, gys = CORNERS[key]; e_n = Vector((gxs, gys, 0)).normalized()
            ctr = Vector((cc[0] + gxs * (hs[0] - RE), cc[1] + gys * (hs[1] - RE), 0)) + e_n * RE
            e_u = (-e_n).cross(Vector((0, 0, 1))).normalized(); uh = unit
        else:
            ax, sg, uax, usg = FACES[key]; e_n = Vector((0, 0, 0)); e_n[ax] = sg
            e_u = Vector((0, 0, 0)); e_u[uax] = usg
            ctr = Vector((0, 0, 0)); ctr[0], ctr[1] = cc[0], cc[1]; ctr[ax] = (cc[ax] + sg * hs[ax]); uh = half[uax]
        e_v = Vector((0, 0, -1))
        for m in muscles:
            for f in ('u', 'v', 'w', 'h', 'height'):
                if f not in m:
                    print('BAD LIST:', key, m.get('name', '?'), 'needs', f); sys.exit(1)
            sink = m.get('sink', 0.06); a = math.radians(m.get('turn', 0))
            a1 = e_u * math.cos(a) + e_v * math.sin(a); a2 = -e_u * math.sin(a) + e_v * math.cos(a)
            pos = ctr + e_u * (m['u'] * uh) - e_n * sink; pos.z = half.z - m['v'] * h
            rz = m['height'] * w + sink
            grow = 1 / math.sqrt(max(1 - (sink / rz) ** 2, 0.2))
            r1 = m['w'] * uh * grow; r2 = m['h'] * h * grow
            if key not in CORNERS and abs(m['u']) + m['w'] * max(abs(math.cos(a)), 0.3) > 1.05:
                warn.append(f"{key} '{m.get('name', '?')}' runs past the face's side edge (blended: it wraps)")
            L = P - np.array(pos, np.float32)
            l1 = L @ np.array(a1, np.float32); l2 = L @ np.array(a2, np.float32); l3 = L @ np.array(e_n, np.float32)
            r1e = r1 * np.clip(1 - m.get('taper', 0) * l2 / r2, 0.4, 1.6)      # + taper: wider at the top
            k0 = np.sqrt((l1 / r1e) ** 2 + (l2 / r2) ** 2 + (l3 / rz) ** 2)
            k1 = np.sqrt((l1 / r1e ** 2) ** 2 + (l2 / r2 ** 2) ** 2 + (l3 / rz ** 2) ** 2)
            pad = k0 * (k0 - 1) / np.maximum(k1, 1e-8)
            field = smin(field, pad, m.get('blend', spec['blend']))
    g = vdb.FloatGrid(); g.background = -1.0; g.name = 'density'
    g.copyFromArray(np.ascontiguousarray(-field), ijk=tuple(int(x) for x in i0), tolerance=1e-6)
    g.transform = vdb.createLinearTransform(voxelSize=V)
    tmp = os.path.join(tempfile.gettempdir(), f'{part}_clay.vdb'); vdb.write(tmp, grids=[g])
    bpy.ops.object.volume_import(filepath=tmp, align='WORLD', location=(0, 0, 0)); vol = bpy.context.object
    me = bpy.data.meshes.new(part); ob = bpy.data.objects.new(part, me); bpy.context.scene.collection.objects.link(ob)
    vm = ob.modifiers.new('surface', 'VOLUME_TO_MESH'); vm.object = vol; vm.threshold = 0.0; vm.resolution_mode = 'GRID'
    bpy.context.view_layer.objects.active = ob; ob.select_set(True); bpy.ops.object.modifier_apply(modifier='surface')
    bpy.data.objects.remove(vol); os.remove(tmp)
    return ob

if BLEND:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    ob = blended_build()
else:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    bpy.ops.mesh.primitive_cube_add(size=1); box = bpy.context.object; box.scale = (w, d, h)
    bpy.ops.object.transform_apply(scale=True)
    bv = box.modifiers.new('bevel', 'BEVEL'); bv.width = BEV; bv.segments = 4
    bpy.ops.object.modifier_apply(modifier='bevel')
    parts = [box]
    for key, muscles in spec.get('faces', {}).items():
        ax, sg, uax, usg = FACES[key]
        e_u = Vector((0, 0, 0)); e_u[uax] = usg
        e_v = Vector((0, 0, -1)); e_n = Vector((0, 0, 0)); e_n[ax] = sg
        for m in muscles:
            for f in ('u', 'v', 'w', 'h', 'height'):
                if f not in m:
                    print('BAD LIST:', key, m.get('name', '?'), 'needs', f); sys.exit(1)
            sink = m.get('sink', 0.06); a = math.radians(m.get('turn', 0))
            a1 = e_u * math.cos(a) + e_v * math.sin(a); a2 = -e_u * math.sin(a) + e_v * math.cos(a)
            pos = Vector((0, 0, 0)); pos[uax] = usg * m['u'] * half[uax]; pos[2] = half[2] - m['v'] * h
            pos[ax] = sg * (half[ax] - sink)
            rz = m['height'] * w + sink
            grow = 1 / math.sqrt(max(1 - (sink / rz) ** 2, 0.2))      # so the footprint ON the face is w by h
            r1 = m['w'] * half[uax] * grow; r2 = m['h'] * h * grow
            reach = abs(m['u']) + m['w'] * max(abs(math.cos(a)), 0.3)
            if reach > 1.05:
                warn.append(f"{key} '{m.get('name', '?')}' runs {reach - 1:.2f} past the face's side edge")
            bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1); el = bpy.context.object
            el.matrix_world = Matrix.Translation(pos) @ Matrix((a1 * r1, a2 * r2, e_n * rz)).transposed().to_4x4()
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            parts.append(el)
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = box; bpy.ops.object.join()
    ob = bpy.context.object; ob.name = part; ob.data.name = part
    rm = ob.modifiers.new('clay', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = spec.get('voxel', 0.010)
    bpy.ops.object.modifier_apply(modifier='clay')
sm = ob.modifiers.new('smooth', 'CORRECTIVE_SMOOTH'); sm.iterations = spec.get('smooth', 6); sm.smooth_type = 'LENGTH_WEIGHTED'
sm.use_only_smooth = True; bpy.ops.object.modifier_apply(modifier='smooth')
# Contact areas flat (the part map's "-X:0-1" form: a side face and the span of the height, from the top, that a
# neighbour touches): nothing a pad pushes out passes that face there, so the patch stays a flat, straight edge.
CONTACTS = []
for c in spec.get('contacts', []):
    side, span = (c.split(':') + ['0-1'])[:2]; a0, a1 = (float(x) for x in span.split('-'))
    CONTACTS.append(({'X': 0, 'Y': 1, 'Z': 2}[side[1]], 1 if side[0] == '+' else -1, half.z - a1 * h, half.z - a0 * h))
def flatten(mesh):
    for v in mesh.vertices:                     # joint ends flat: nothing past the block's top and bottom
        v.co.z = max(-half.z, min(half.z, v.co.z))
        for ax, sg, zlo, zhi in CONTACTS:
            if zlo - 1e-6 <= v.co.z <= zhi + 1e-6 and sg * v.co[ax] > half[ax]:
                v.co[ax] = sg * half[ax]
flatten(ob.data)
tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
# The full-detail build is kept beside the game piece as <part>_high (hidden in renders), so a bake step of your own
# can put its detail onto the light piece later. The plain decimate below is a simple cut; swap in your own optimizer if you have one.
high = ob.copy(); high.data = ob.data.copy(); high.name = high.data.name = f'{part}_high'
bpy.context.scene.collection.objects.link(high); high.hide_render = True
for p in high.data.polygons:
    p.use_smooth = True
high_tris = tris
if tris > TRIS:
    dc = ob.modifiers.new('budget', 'DECIMATE'); dc.ratio = TRIS / tris; bpy.ops.object.modifier_apply(modifier='budget')
    flatten(ob.data)                            # the cut can move joint-end and contact points: flat again
for p in ob.data.polygons:
    p.use_smooth = True
tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)

# The drawing's look: glossy skin, key light from the camera's upper left, soft fill, the blue-grey background.
mat = bpy.data.materials.new('skin'); mat.use_nodes = True
bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
bsdf.inputs['Base Color'].default_value = (*SKIN, 1); bsdf.inputs['Roughness'].default_value = 0.30
ob.data.materials.clear(); ob.data.materials.append(mat)
sc = bpy.context.scene
wd = bpy.data.worlds.new('W'); sc.world = wd; wd.use_nodes = True
wd.node_tree.nodes['Background'].inputs[0].default_value = (*BG, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = 0.6
sc.render.engine = 'CYCLES'; sc.cycles.samples = 64; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 768, 1024; sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
key = bpy.data.objects.new('key', bpy.data.lights.new('key', 'AREA')); key.data.energy = 700; key.data.size = 1.5
fill = bpy.data.objects.new('fill', bpy.data.lights.new('fill', 'AREA')); fill.data.energy = 90; fill.data.size = 6
for L in (key, fill):
    sc.collection.objects.link(L)
lo = Vector([min(v.co[i] for v in ob.data.vertices) for i in range(3)])
hi = Vector([max(v.co[i] for v in ob.data.vertices) for i in range(3)]); c = (lo + hi) / 2
ext = hi - lo      # ortho_scale spans the render's long side (its height); each view framed so its width fits too
for view, ang in (('front', 0), ('quarter', 45), ('side', 90), ('back', 180), ('right', 270)):
    t = math.radians(ang); fwd = Vector((math.sin(t), -math.cos(t), 0))      # camera sits on this side
    wide = abs(ext.x * math.cos(t)) + abs(ext.y * math.sin(t))               # the part's width in this view
    cam.data.ortho_scale = max(ext.z, wide / (768 / 1024)) * 1.30
    right = (-fwd).cross(Vector((0, 0, 1))).normalized()
    cam.location = c + fwd * 10; cam.rotation_euler = (-fwd).to_track_quat('-Z', 'Y').to_euler()
    for L, side, up, dist in ((key, -1.0, 1.3, 3), (fill, 1.0, 0.2, 7)):
        L.location = c + fwd * dist + right * side * 4.5 + Vector((0, 0, up * 5.5))
        L.rotation_euler = (c - L.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(out, f'clay-{view}.png'); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f'{part}.blend'))
json.dump({'part': part, 'triangles': tris, 'high_triangles': high_tris, 'budget': TRIS, 'warnings': warn}, open(os.path.join(out, 'build.json'), 'w'), indent=1)
print(f'CLAY {part}: {tris} triangles (budget {TRIS}; {part}_high kept, {high_tris})')
for x in warn:
    print('WARN', x)
