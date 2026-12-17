"""The model wearing a picture, photographed from one saved camera and light.

A painting judged only flat, on its sheet, can pass texture_check.py and still sit stretched or patchy on the model, and
relief_maps.py measures bumps on the flat map, not on a curved piece. This tool puts the picture on the saved model and looks.
Like trying a coat on, not holding the cloth up: and every fitting is photographed from the same spot under the same lamp, so
two revisions can be compared (the saved camera and light are look.json).

    <blender> --background --factory-startup --python paint_look.py -- <asset.glb|.blend> <out dir> [--atlas <picture.png>]
            [--normal <normal.png>] [--roughness <roughness.png>] [--metal <metalness.png>] [--only A,B]
            [--closeup Name[:back],Name ...] [--look <look.json>] [--sweep 8] [--size 960x720] [--samples 16]

A Blender script, so a heavy job: run one at a time. Never saves the file it opens.

- BEFORE PAINT, the ring test: --atlas <rings.png> (uv_health.py check --rings writes it). Every ring must stay round on the
  model; a ring that wraps as an oval or grows corners is squashed UVs there: fix the mapping, never the painting.
- AFTER PAINT: --atlas <the untouched painting>. Writes front.png and back.png (the front is Blender's own Front view, seen
  from -Y) and one closeup-<Name>.png per --closeup piece (Name:back shoots it from behind; whatever stands between the camera
  and the piece is cut away, its neighbours stay). READ them: a round motif with
  corners on the model is UV stretch; a seam whose two sides disagree shows here and nowhere else.
- With no --atlas the file's own materials are photographed (the painted export, as it will be uploaded).
- look.json is written on the first run and READ with --look on every later run of the same asset, so every revision is seen
  from the same place in the same light.
- --sweep K: K more frames from the front with the lamp swung round at a low angle (sweep-<i>.png). Reported: how much of the
  model changes light across the sweep, and, when bump or finish maps are given, how much they change the light against the
  same frames WITHOUT them. Maps that change it by less than 0.004 (of black to white, averaged) FAIL: they do nothing on the
  model, whatever the flat map measured. A starting number: change it for your assets.

Colours are rendered with the Standard view (no film look), so the painting's colours come out as painted.
Last line `paint_look: PASS (<what was written>)` or `paint_look: FAIL (<reasons>)`, exit 1 on a FAIL.
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import names  # noqa: E402  the one list of review-ground names

MAPS_MIN = 0.004                                   # the least the maps must change the light on the model, averaged
KEY_LEFT, KEY_UP, SWEEP_UP, SWEEP_ARC = 35.0, 40.0, 18.0, 70.0   # degrees: the lamp left of the camera and above; the sweep's height and half arc


def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if len(a) < 2:
        print(__doc__)
        sys.exit(2)
    o = {'src': a[0], 'out': os.path.abspath(a[1])}
    i = 2
    while i < len(a):
        if a[i] in ('--atlas', '--normal', '--roughness', '--metal', '--only', '--closeup', '--look', '--sweep', '--size', '--samples') and i + 1 < len(a):
            o[a[i][2:]] = a[i + 1]
            i += 2
        else:
            print('paint_look: FAIL (unknown option %s)' % a[i])
            sys.exit(1)
    return o


def pieces(only):
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH' and (
        (o.name in only) if only else (not o.hide_render and not names.is_review_ground(o.name)))]
    return obs, sorted(set(only or []) - {o.name for o in obs})


def box(obs):
    pts = np.array([tuple(o.matrix_world @ Vector(c)) for o in obs for c in o.bound_box])
    return pts.min(0), pts.max(0)


def wear(obs, o):
    """One material carrying the given pictures, put on every piece that has UVs. Returns it, its node tree's links to the bump
    and finish maps (so the sweep can take them off and put them back), and the pieces left bare (no UVs)."""
    mat = bpy.data.materials.new('paint_look')
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')

    def tex(path, colour):
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(os.path.abspath(path))
        if not colour:
            n.image.colorspace_settings.name = 'Non-Color'
        return n

    nt.links.new(tex(o['atlas'], True).outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.6
    extra = []
    if o.get('normal'):
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(tex(o['normal'], False).outputs['Color'], nm.inputs['Color'])
        extra.append((nm.outputs['Normal'], bsdf.inputs['Normal']))
    if o.get('roughness'):
        extra.append((tex(o['roughness'], False).outputs['Color'], bsdf.inputs['Roughness']))
    if o.get('metal'):
        extra.append((tex(o['metal'], False).outputs['Color'], bsdf.inputs['Metallic']))
    for a, b in extra:
        nt.links.new(a, b)
    bare = []
    for ob in obs:
        if not ob.data.uv_layers:
            bare.append(ob.name)
            continue
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    return nt, extra, bare


def stage(size, samples):
    sc = bpy.context.scene
    engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
    sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in engines else 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = 'Standard'
    try:
        sc.eevee.taa_render_samples = samples
    except Exception:
        pass
    world = bpy.data.worlds.new('paint_look')
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.5, 0.5, 0.5, 1)
    bg.inputs[1].default_value = 0.35
    sc.world = world
    for ob in list(sc.objects):                    # the file's own lamps and cameras would change the look from asset to asset
        if ob.type in ('LIGHT', 'CAMERA'):
            ob.hide_render = True
    cam = bpy.data.objects.new('paint_look_cam', bpy.data.cameras.new('paint_look_cam'))
    sun = bpy.data.objects.new('paint_look_sun', bpy.data.lights.new('paint_look_sun', 'SUN'))
    sc.collection.objects.link(cam)
    sc.collection.objects.link(sun)
    sc.camera = cam
    return sc, cam, sun


def around(az, up):
    """A unit direction from the target: az degrees round from the front (-Y) toward the right (+X), `up` degrees above level."""
    a, u = math.radians(az), math.radians(up)
    return Vector((math.sin(a) * math.cos(u), -math.cos(a) * math.cos(u), math.sin(u)))


def fit(lo, hi, lens, up, size):
    """How far back the camera stands so a box (lo, hi) fills the frame from the front or the back, with a margin. Standing
    back by the box's ball leaves a model three pieces deep a tenth of the frame: this fits its width and its height as
    seen, then steps back by half its depth."""
    ex, ey, ez = (float(v) for v in (np.asarray(hi) - np.asarray(lo)))
    ar = size[0] / size[1]
    tan_w, tan_h = (18.0 / lens, 18.0 / lens / ar) if ar >= 1 else (18.0 / lens * ar, 18.0 / lens)
    u = math.radians(up)
    half_w, half_h = ex / 2, ez / 2 * math.cos(u) + ey / 2 * math.sin(u)
    return (max(half_w / tan_w, half_h / tan_h, 0.05) + ey / 2) * 1.12


def aim(ob, at, target):
    ob.location = at
    ob.rotation_euler = (Vector(target) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()


def shoot(sc, cam, sun, look, target, dist, cam_az, sun_az, sun_up, path, near=None):
    cam.data.lens = look['lens']
    cam.data.clip_start, cam.data.clip_end = (near if near else max(0.01, dist / 200)), dist * 20 + 100
    aim(cam, Vector(target) + around(cam_az, look['camera_up']) * dist, target)
    aim(sun, Vector(target) + around(sun_az, sun_up) * dist, target)
    sun.data.energy = look['lamp']
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def light_of(path):
    """A rendered picture as brightness 0..1 (as saved) and the model's own pixels."""
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = 'Non-Color'
    px = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)
    bpy.data.images.remove(im)
    return px[..., 0] * 0.299 + px[..., 1] * 0.587 + px[..., 2] * 0.114, px[..., 3] > 0.5


def main():
    o = args()
    out = o['out']
    os.makedirs(out, exist_ok=True)
    fails, wrote = [], []
    for k in ('atlas', 'normal', 'roughness', 'metal', 'look'):
        if o.get(k) and not os.path.isfile(o[k]):
            fails.append('not there: %s' % o[k])
    if not os.path.isfile(o['src']):
        fails.append('not there: %s' % o['src'])
    if fails:
        print('paint_look: FAIL (%s)' % '; '.join(fails))
        sys.exit(1)
    if o['src'].lower().endswith('.blend'):
        bpy.ops.wm.open_mainfile(filepath=o['src'])
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=o['src'])
    only = [n for n in o['only'].split(',') if n] if o.get('only') else None
    obs, missing = pieces(only)
    if missing:
        fails.append('no piece named %s in the file' % ', '.join(missing))
    if not obs:
        print('paint_look: FAIL (%s)' % '; '.join(fails + ['nothing to photograph: no mesh']))
        sys.exit(1)
    shown = {ob.name for ob in obs}
    for ob in bpy.context.scene.objects:           # only the named pieces are in the picture
        if ob.type == 'MESH' and ob.name not in shown:
            ob.hide_render = True
    nt, extra = None, []
    if o.get('atlas'):
        nt, extra, bare = wear(obs, o)
        if bare:
            fails.append('%d piece(s) with no UV map cannot wear the picture (%s)' % (len(bare), ', '.join(bare[:6])))
    elif o.get('normal') or o.get('roughness') or o.get('metal'):
        fails.append('--normal, --roughness and --metal go with --atlas')

    size = tuple(int(v) for v in o.get('size', '960x720').lower().split('x'))
    sc, cam, sun = stage(size, int(o.get('samples', 16)))
    if o.get('look'):
        look = json.load(open(o['look'], encoding='utf-8'))
        print('look: read from %s (the same camera and light as the run that wrote it)' % o['look'])
    else:
        lo, hi = box(obs)
        lens, cam_up = 50.0, 8.0
        look = {'target': [float(v) for v in (lo + hi) / 2], 'distance': fit(lo, hi, lens, cam_up, size),
                'lens': lens, 'camera_up': cam_up, 'lamp': 3.0, 'key_left': KEY_LEFT, 'key_up': KEY_UP, 'size': list(size),
                'engine': sc.render.engine, 'made_from': os.path.basename(o['src'])}
        json.dump(look, open(os.path.join(out, 'look.json'), 'w', encoding='utf-8'), indent=1)
        wrote.append('look.json')
    tgt, dist = look['target'], look['distance']

    for name, az in (('front', 0.0), ('back', 180.0)):
        shoot(sc, cam, sun, look, tgt, dist, az, az - look['key_left'], look['key_up'], os.path.join(out, name + '.png'))
        wrote.append(name + '.png')
    for spec in [s for s in o.get('closeup', '').split(',') if s]:
        nm, _, side = spec.partition(':')
        ob = bpy.data.objects.get(nm)
        if ob is None or ob.type != 'MESH':
            fails.append('no piece named %s for a close-up' % nm)
            continue
        lo, hi = box([ob])
        r = float(np.linalg.norm(hi - lo)) / 2 or 0.5
        az = 180.0 if side == 'back' else 0.0
        d = fit(lo, hi, look['lens'], look['camera_up'], size)
        # whatever stands between the camera and this piece is cut away (a twin, a wall), so the piece is always seen; its
        # neighbours beside and behind it stay in the picture, since a seam is judged against them
        shoot(sc, cam, sun, look, [float(v) for v in (lo + hi) / 2], d, az, az - look['key_left'], look['key_up'],
              os.path.join(out, 'closeup-%s.png' % nm), near=max(0.01, d - r * 1.02))
        wrote.append('closeup-%s.png' % nm)

    k = int(o.get('sweep', 0))
    if k >= 2:
        def sweep(tag):
            frames = []
            for i in range(k):
                az = -SWEEP_ARC + 2 * SWEEP_ARC * i / (k - 1)
                p = os.path.join(out, '%s-%d.png' % (tag, i))
                shoot(sc, cam, sun, look, tgt, dist, 0.0, az, SWEEP_UP, p)
                frames.append(light_of(p))
            return frames
        full = sweep('sweep')
        wrote.append('sweep-0..%d.png' % (k - 1))
        model = full[0][1]
        stack = np.stack([f[0] for f in full])
        moves = float(((stack.max(0) - stack.min(0))[model] > 0.1).mean()) if model.any() else 0.0
        print('the light sweep: %.0f%% of the model changes light by more than 0.1 as the lamp swings (%d frames)' % (moves * 100, k))
        rep = {'frames': k, 'moves': round(moves, 3)}
        if extra:
            for link in list(nt.links):            # the same frames without the bump and finish maps
                if any(link.from_socket == a and link.to_socket == b for a, b in extra):
                    nt.links.remove(link)
            plain = sweep('sweep-base')
            effect = float(np.mean([np.abs(f[0] - p[0])[model].mean() for f, p in zip(full, plain)])) if model.any() else 0.0
            for a, b in extra:
                nt.links.new(a, b)
            rep['maps_effect'] = round(effect, 4)
            print('the maps on the model: they change the light by %.4f on average against the same frames without them (least %.3f)'
                  % (effect, MAPS_MIN))
            if effect < MAPS_MIN:
                fails.append('the bump and finish maps do nothing on the model (%.4f): raise the relief\'s depth or paint a stronger '
                             'relief, then measure again' % effect)
        json.dump(rep, open(os.path.join(out, 'sweep.json'), 'w', encoding='utf-8'), indent=1)
    elif extra:
        print('the maps on the model: NOT MEASURED (give --sweep 8 to measure what the bump and finish maps do under a moving lamp)')

    print('wrote in %s: %s' % (out, ', '.join(wrote)))
    print('READ front.png and back.png (and every close-up): rings round, no motif with corners, no seam whose sides disagree.')
    print('paint_look: FAIL (%s)' % '; '.join(fails) if fails else 'paint_look: PASS (%s)' % ', '.join(wrote))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
