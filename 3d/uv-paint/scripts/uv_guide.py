"""Draw a mesh's real UV layout as a picture, to give the painter as a reference when it paints the texture.

Why: an image model paints a texture blind, and then the bands, panels and trims land on the wrong faces. With the layout
picture attached ("paint INSIDE the shapes; the grey is unused; keep the outlines exactly where they are"), the painting lines
up with the model.

    blender --background --factory-startup --python uv_guide.py -- <file.blend|.glb> <out.png> [--only Name,Name] [--size 1024]
            [--edge-mode match|worn|none] [--edge-frac 0.01 | --edge-px N] [--priority-group paint_priority]
            [--cards Name,Name] [--tiled Name,Name] [--pad N]

The picture: unused space mid grey, used UV islands white, every UV edge dark, and each island tinted faintly by which way its faces
point (top = light blue, front/back = light orange, sides = light green) so the painter can tell a lid from a wall.
After painting: lay the painting over this guide and check the outlines still line up before using it.

COLOUR BY NUMBER:

    blender --background --factory-startup --python uv_guide.py -- <file> <out.png> --by-material <texture key.json> [--column <name>]

Every face is filled with the flat KEY colour of its material slot (its Blender material is named slot_<name> or <name>, see
texkey.py for the key's format), so the painter knows which island is wood and which is iron. Also writes <out>-legend.png (key
colour, slot, what to paint, the paint colour) and <out>-prompt.txt (the paint request to send with the template and the
concept). A face whose material matches no slot is drawn magenta-black stripes and listed: fix the material name before
painting. Check the painting with texture_check.py.

IT FAILS: the last line is `uv_guide: PASS` or `uv_guide: FAIL (<reasons>)` with exit code 1, after every picture and text is
written, when patches overlap past the limit, when a side face is tilted (--allow-tilted Name,Name accepts objects that are
tilted on purpose, like round stone steps or a leaf rosette), when a material matches no slot, when two key colours or a key and
a colour drawn here are too alike, or when nothing was drawn.

EVERY MODEL GOES THROUGH HERE:
- THE MESH AS IT IS SAVED. Every piece is drawn with its modifiers worked out, and only the pieces an export saves (visible in
  renders, not the review ground). Build the edges first, THEN draw the template; `uv_health.py check <saved.glb> --counts`
  proves the two are one mesh.
- THE PATTERN IS CHECKED FIRST. uv_health.py's maths (one home, imported here) runs on what is drawn: a piece with no UVs, faces
  off the sheet or with no room, pieces on top of each other (true copies at one size share a painting; --cards Name,Name are
  the see-through leaf cards that reuse a picture on purpose; --tiled Name,Name are pieces whose paint is one seamless picture
  repeated, which get no place on a template and are judged for squashing only), islands closer than --pad px, squashing. Any
  of them is a FAIL.
- THE EDGE ANSWER. --edge-mode match|worn|none is the owner's answer to the edge question (paint_record.py brief): `none` writes
  no edge guide and tells the painter to add no edge accents; `match` adds "as the reference shows it"; `worn` is the heavier
  worn brushing (what --edge-guide alone means).
- MEASURED BANDS. --edge-frac 0.01 draws each piece's bands 1% of that piece's size on the sheet wide (measure the wear against
  the part in the reference: wear 1% of a 400 px part is about 4 px); --edge-px N sets one width for the sheet. Neither: a
  fixed band. The widths go into the painter's words.
- PRIORITY MARKS. Edges whose two ends are in the vertex group `paint_priority` (--priority-group renames it) are drawn TEAL:
  an end, a tip or a small face that must not come back unpainted.
- <out>-guide.json: every piece's triangle count (and how many came from modifiers), its band width, the health numbers and the
  result. `uv_health.py check <saved.glb> --counts <out>-guide.json` proves the saved file is still this mesh.
- NO PROJECT'S DEFAULT. The colour column (--column) and the style words come from the texture key itself (texkey.py).
"""
import json
import os
import re
import sys
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import names       # noqa: E402  the one list of review-ground names (the export skips them; so does the template)
import texkey      # noqa: E402  the one reader of a texture key
import uv_health   # noqa: E402  the one home of the UV maths


# --edge-guide also writes <out>-edges.png: the same layout with every real corner marked, ivory where it sticks out, navy
# where it folds in, sent to the painter BETWEEN the template and the style picture.
# Its words for the painter live in edge-words.txt.
EDGE_WORDS_FILE = os.path.join(HERE, 'edge-words.txt')

# What this tool draws on a template besides the key colours. The drawing below and the key check both read these.
UNUSED = (0.5, 0.5, 0.5)                           # unused space: saved as #808080 (the prompt calls it mid grey #7F7F7F)
BORDER = (0.12, 0.12, 0.14)                        # every UV edge
ARROW, ARROW_RIM = (1.0, 1.0, 1.0), (0.1, 0.1, 0.1)   # the "up" arrows: a white shaft with a dark rim
NO_SLOT = ((1.0, 0.0, 1.0), (0.0, 0.0, 0.0))       # magenta and black stripes: a face whose material matches no slot
KEY_FROM_DRAWN, KEY_FROM_KEY = 60, 50              # the least RGB distance (0-255) a key keeps from those, and from another key


def hexrgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def slot_of(mat_name, slots):
    n = (mat_name or '').lower()
    for s in slots:
        if n == s or n.startswith('slot_' + s) or n.split('.')[0] == s:
            return s
    return None


def key_clashes(key, only_slots=None, arrows=True, stripes=True):
    """Every slot's key colour stands apart from what this tool draws itself (the unused grey, the border lines, the arrows, the
    no-slot stripes), pure white, pure black, the mid grey, and every other key. Why: a painting comes back wrong when a key is
    too near something else in the picture (a slot keyed #000000, the no-slot stripes' black, came back painted black).
    Returns one line per clash, naming the pair and the distance. With only_slots, only the keys ON THIS TEMPLATE are judged, and
    only against what is drawn on it (no arrows, no rims; no stripes when every material found its slot): a pair that never meets
    on one picture cannot be confused."""
    to255 = lambda c: tuple(int(v * 255 + 0.5) for v in c)      # the way Blender saves a float picture as 8-bit
    drawn = {}
    for name, c in (('the unused grey', to255(UNUSED)), ('mid grey', (127, 127, 127)), ('the border lines', to255(BORDER)),
                    ('the arrow rims', to255(ARROW_RIM)), ('the arrows', to255(ARROW)), ('pure white', (255, 255, 255)),
                    ('the no-slot stripes', to255(NO_SLOT[0])), ('the no-slot stripes', to255(NO_SLOT[1])), ('pure black', (0, 0, 0))):
        if c not in drawn:
            drawn[c] = name
        elif name not in drawn[c]:                 # pure white is the arrows' white: one row, both names
            drawn[c] += ' / ' + name
    if not arrows:
        drawn = {c: n for c, n in drawn.items() if 'arrow' not in n or 'pure white' in n}
    if not stripes:
        drawn = {c: n for c, n in drawn.items() if 'stripes' not in n or 'pure' in n}
    fails, rgb = [], {}
    for s, k in key.items():
        if only_slots is not None and s not in only_slots:
            continue
        h = str(k.get('key', ''))
        if not re.fullmatch(r'#[0-9A-Fa-f]{6}', h):
            fails.append('%s has no #RRGGBB key colour (%r)' % (s, h))
            continue
        rgb[s] = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
    for s, c in rgb.items():
        for d, name in drawn.items():
            dist = float(np.linalg.norm(c - np.array(d, float)))
            if dist <= KEY_FROM_DRAWN:
                fails.append('%s %s is %.0f from %s #%02X%02X%02X (needs more than %d)' % (s, key[s]['key'], dist, name, *d, KEY_FROM_DRAWN))
    names = list(rgb)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            dist = float(np.linalg.norm(rgb[a] - rgb[b]))
            if dist <= KEY_FROM_KEY:
                fails.append('%s %s and %s %s are %.0f apart (need more than %d)' % (a, key[a]['key'], b, key[b]['key'], dist, KEY_FROM_KEY))
    return fails


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    src, out = argv[0], os.path.abspath(argv[1])   # absolute: Blender with no saved file puts a relative path at the top
                                                   # of the drive, not in the project
    opt = lambda name, default=None: argv[argv.index(name) + 1] if name in argv else default
    only = opt('--only').split(',') if '--only' in argv else None
    S = int(opt('--size', 1024))
    key, key_doc = texkey.load(opt('--by-material')) if '--by-material' in argv else (None, {})
    base_col = texkey.column(key_doc) if key is not None else None
    biome = opt('--column') or opt('--biome') or base_col    # the colour column to paint in (the key's own when none is asked)
    edge_mode = opt('--edge-mode')                 # the owner's answer to the edge question: match | worn | none
    if edge_mode not in (None, 'match', 'worn', 'none'):
        print('uv_guide: FAIL (--edge-mode is match, worn or none)')
        sys.exit(1)
    want_edges = ('--edge-guide' in argv or edge_mode in ('match', 'worn')) and edge_mode != 'none'
    edge_mode = edge_mode or ('worn' if want_edges else None)
    edge_px = int(opt('--edge-px')) if '--edge-px' in argv else None
    edge_frac = float(opt('--edge-frac')) if '--edge-frac' in argv else None
    prio_group = opt('--priority-group', 'paint_priority')
    cards = set(opt('--cards', '').split(',')) - {''}
    tiled = set(opt('--tiled', '').split(',')) - {''}
    pad = int(opt('--pad')) if '--pad' in argv else None
    allow_tilted = set(argv[argv.index('--allow-tilted') + 1].split(',')) if '--allow-tilted' in argv else set()
    guide_marks = []                               # (uv a, uv b, kind, half width) for the edge guide; kind: out | in | prio
    pieces, counts, bands = [], {}, {}             # what uv_health judges, and what <out>-guide.json records
    used, unmatched = {}, {}
    arrows = []
    tilted = {}                                    # object name -> side faces whose up is not up on the template
    fails = []                                     # the reasons on the last line, uv_guide: FAIL (...)
    if key is not None:                            # the whole key, as a note: a clash fails only where it meets (below)
        clash = key_clashes(key)
        print('key colours: %d slots, %s' % (len(key), 'all apart' if not clash else '%d pair(s) too close somewhere in the key '
              '(fails only on a template where both meet): %s' % (len(clash), ' | '.join(clash))))

    if src.lower().endswith('.blend'):
        bpy.ops.wm.open_mainfile(filepath=src)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=src)

    img = np.full((S, S, 3), UNUSED, dtype=np.float32)
    cover = np.zeros((S, S), dtype=np.int16)      # how many faces' interiors cover each pixel centre: 2+ = patches on top of each other
    density = {}                                   # slot -> [world area in square studs, picture area in square pixels]
    edges = []
    n_obj = 0
    dg = bpy.context.evaluated_depsgraph_get()
    left_out = []
    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH' or (only and ob.name not in only):
            continue
        if not only and (ob.hide_render or names.is_review_ground(ob.name)):
            left_out.append('%s (%s)' % (ob.name, 'hidden from renders' if ob.hide_render else 'a review-ground name'))
            continue                               # the export does not save it, so it is not painted
        raw_tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        eo = ob.evaluated_get(dg)                  # the mesh as the export saves it: modifiers worked out
        me = eo.to_mesh()
        me.calc_loop_triangles()
        n_tri = len(me.loop_triangles)
        counts[ob.name] = {'triangles': n_tri, 'from_modifiers': n_tri - raw_tris}
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', co)
        world = co.astype(np.float64).reshape(-1, 3) @ np.array(ob.matrix_world.to_3x3()).T + np.array(ob.matrix_world.translation)
        tv = np.empty(n_tri * 3, np.int32)
        me.loop_triangles.foreach_get('vertices', tv)
        if not me.uv_layers:
            print('no UVs:', ob.name)
            pieces.append({'name': ob.name, 'uv': np.zeros((0, 3, 2)), 'pos': world[tv].reshape(-1, 3, 3), 'no_uv': n_tri})
            eo.to_mesh_clear()
            continue
        uv = me.uv_layers.active.data
        flat = np.empty(len(me.loops) * 2, np.float32)
        uv.foreach_get('uv', flat)
        tl = np.empty(n_tri * 3, np.int32)
        me.loop_triangles.foreach_get('loops', tl)
        tri_uv = flat.astype(np.float64).reshape(-1, 2)[tl].reshape(-1, 3, 2)
        tri_uv[..., 1] = 1.0 - tri_uv[..., 1]      # v counted down from the top, as the saved picture's rows and a .glb's UVs are
        pieces.append({'name': ob.name, 'uv': tri_uv, 'pos': world[tv].reshape(-1, 3, 3)})
        if ob.name in tiled:                       # its paint is its own repeated picture: judged, never drawn on this template
            left_out.append('%s (tiled: one picture repeated, so it has no place on a template)' % ob.name)
            eo.to_mesh_clear()
            continue
        n_obj += 1
        piece_px = float(uv_health._area_uv(tri_uv * S).sum()) ** 0.5      # the piece's size on the sheet, as the side of a square
        half = (max(1, edge_px // 2) if edge_px else max(1, int(round(edge_frac * piece_px / 2))) if edge_frac
                else max(2, S // 200))             # the band's half width in px (neither option: the old fixed band)
        bands[ob.name] = 2 * half + 1
        for tri in me.loop_triangles:
            p = np.array([uv[i].uv[:] for i in tri.loops]) * (S - 1)
            n = tri.normal
            tint = (0.85, 0.92, 1.0) if abs(n.z) > 0.7 else ((1.0, 0.9, 0.8) if abs(n.y) >= abs(n.x) else (0.88, 1.0, 0.88))
            if key is not None:
                mi = me.polygons[tri.polygon_index].material_index
                mname = me.materials[mi].name if mi < len(me.materials) and me.materials[mi] else ''
                sl = slot_of(mname, key)
                if sl:
                    tint = hexrgb(key[sl]['key'])
                    used[sl] = used.get(sl, 0) + 1
                else:
                    tint = None
                    unmatched['%s / %s' % (ob.name, mname)] = unmatched.get('%s / %s' % (ob.name, mname), 0) + 1
            x0, y0 = np.floor(p.min(0)).astype(int)
            x1, y1 = np.ceil(p.max(0)).astype(int)
            x0, y0, x1, y1 = max(0, x0), max(0, y0), min(S - 1, x1), min(S - 1, y1)
            if x1 < x0 or y1 < y0:
                continue
            xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            (ax, ay), (bx, by), (cx, cy) = p
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-9:
                continue
            w1 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
            w2 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
            inside = (w1 >= -0.01) & (w2 >= -0.01) & (1 - w1 - w2 >= -0.01)
            cover[y0:y1 + 1, x0:x1 + 1] += ((w1 > 0) & (w2 > 0) & (1 - w1 - w2 > 0)).astype(np.int16)   # strict: shared edges not counted twice
            blk = img[y0:y1 + 1, x0:x1 + 1]
            if tint is None:                       # no slot: stripes, so it cannot be mistaken for a material
                stripe = ((xs + ys) // 6 % 2 == 0)
                blk[inside & stripe] = NO_SLOT[0]
                blk[inside & ~stripe] = NO_SLOT[1]
            else:
                blk[inside] = tint
        if key is not None:                        # "up" arrows: which way is up on the real object, so grain and ridges land right
            mw = ob.matrix_world
            for poly in me.polygons:
                nz = (mw.to_3x3() @ poly.normal).normalized().z
                if abs(nz) > 0.7 or len(poly.loop_indices) < 3:
                    continue
                li = list(poly.loop_indices)
                U = np.array([uv[i].uv[:] for i in li]) * (S - 1)
                area = 0.5 * abs(np.dot(U[:, 0], np.roll(U[:, 1], 1)) - np.dot(U[:, 1], np.roll(U[:, 0], 1)))
                if area < (S * 0.035) ** 2:
                    continue
                Z = np.array([(mw @ me.vertices[me.loops[i].vertex_index].co).z for i in li])
                M = np.array([U[1] - U[0], U[2] - U[0]])
                if abs(np.linalg.det(M)) < 1e-6:
                    continue
                g = np.linalg.solve(M, np.array([Z[1] - Z[0], Z[2] - Z[0]]))
                if np.linalg.norm(g) < 1e-9:
                    continue
                g = g / np.linalg.norm(g)
                c = U.mean(0)
                ln = min(np.sqrt(area) * 0.35, S * 0.06)
                arrows.append((c - g * ln / 2, c + g * ln / 2, g))
                if g[1] < 0.94:                    # up on the object is not up on the template (UV v grows upward in the saved picture)
                    tilted[ob.name] = tilted.get(ob.name, 0) + 1
        mw = ob.matrix_world
        for poly in me.polygons:                   # texel density: picture pixels per stud of real surface, per slot
            idx = list(poly.loop_indices)
            if len(idx) < 3:
                continue
            P = [mw @ me.vertices[me.loops[i].vertex_index].co for i in idx]
            U = np.array([uv[i].uv[:] for i in idx]) * S
            wa = sum(((P[k] - P[0]).cross(P[k + 1] - P[0])).length / 2 for k in range(1, len(P) - 1))
            ua = 0.5 * abs(np.dot(U[:, 0], np.roll(U[:, 1], 1)) - np.dot(U[:, 1], np.roll(U[:, 0], 1)))
            sl = 'all'
            if key is not None:
                mi = poly.material_index
                mname = me.materials[mi].name if mi < len(me.materials) and me.materials[mi] else ''
                sl = slot_of(mname, key) or 'no slot'
            d = density.setdefault(sl, [0.0, 0.0])
            d[0] += wa
            d[1] += ua
        for poly in me.polygons:
            idx = list(poly.loop_indices)
            for a, b in zip(idx, idx[1:] + idx[:1]):
                edges.append((np.array(uv[a].uv[:]) * (S - 1), np.array(uv[b].uv[:]) * (S - 1)))
        if want_edges:
            edge_marks(ob, me, uv, S, guide_marks, half, prio_group)
        eo.to_mesh_clear()

    for a, b in edges:
        n = int(max(abs(b - a)) * 1.5) + 2
        t = np.linspace(0, 1, n)[:, None]
        pts = np.round(a + (b - a) * t).astype(int)
        pts = pts[(pts[:, 0] >= 0) & (pts[:, 0] < S) & (pts[:, 1] >= 0) & (pts[:, 1] < S)]
        img[pts[:, 1], pts[:, 0]] = BORDER

    for a, b, g in arrows:                         # white shaft and head, a dark rim so it reads on every key colour
        side = np.array([-g[1], g[0]])
        head = [b, b - g * 9 + side * 6, b - g * 9 - side * 6]
        for w, col in ((3, ARROW_RIM), (1, ARROW)):
            for seg in ((a, b), (head[0], head[1]), (head[0], head[2])):
                p0, p1 = seg
                n = int(np.linalg.norm(p1 - p0) * 1.5) + 2
                for t in np.linspace(0, 1, n):
                    q = np.round(p0 + (p1 - p0) * t).astype(int)
                    # clamp BOTH ends: a negative end slices from the far side and draws a white streak across the row
                    ya, yb = min(max(0, q[1] - w), S), min(max(0, q[1] + w + 1), S)
                    xa, xb = min(max(0, q[0] - w), S), min(max(0, q[0] + w + 1), S)
                    if ya < yb and xa < xb:
                        img[ya:yb, xa:xb] = col
    im = bpy.data.images.new('uv_guide', S, S, alpha=True)
    rgba = np.concatenate([img, np.ones((S, S, 1), np.float32)], axis=2)   # Blender images start at the bottom row, like UV v=0
    im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw = out
    im.file_format = 'PNG'
    im.save()
    print('uv guide: %d objects, %d edges -> %s' % (n_obj, len(edges), out))
    tw, tu = sum(v[0] for v in density.values()), sum(v[1] for v in density.values())
    ppst = (tu / tw) ** 0.5 if tw > 0 else 0.0
    per_slot = ', '.join('%s %.0f' % (s, (v[1] / v[0]) ** 0.5) for s, v in sorted(density.items()) if v[0] > 0.01)
    print('density: %.0f px per stud at size %d (%s). Pieces of one building that share a slot should agree within 25%%: '
          'change --size (or the UV scale) so they do, or the same plaster gets big strokes on one wall and small on the next'
          % (ppst, S, per_slot))
    if left_out:                                   # said out loud: a piece silently missing from its template is found too late
        print('left out of this template: %s. (A hidden piece or a review ground is drawn anyway when --only names it.)' % ', '.join(left_out))
    grown = {n: c['from_modifiers'] for n, c in counts.items() if c['from_modifiers']}
    if grown:
        print('modifiers: %s triangle(s) come from modifiers and are drawn as they will be saved (%s). Their UVs are whatever the '
              'modifier made out of the neighbours\' (a bevel\'s are usable): the lines below judge them, and '
              'paint_look.py shows them on the model.' % (sum(grown.values()), ', '.join(
                  '%s %+d' % kv for kv in sorted(grown.items()))))
    health = uv_health.health(pieces, S, pad, cards, tiled)   # the pattern's faults, before any picture call
    for ln in health['lines']:
        print(ln)
    for w in health['warns']:
        print('WARN', w)
    fails += health['fails']
    if n_obj == 0:                                 # a wrong --only name or no UVs: an all-grey template must never pass
        fails.append('nothing drawn: no mesh with UVs%s' % (' named ' + ','.join(only) if only else ''))
    n_prio = 0
    if want_edges:
        n_prio = write_edge_guide(out, cover, guide_marks, S)
    if key is not None:
        edge_words = edge_words_for(edge_mode, bands if (edge_px or edge_frac) else None, n_prio) if (want_edges or edge_mode == 'none') else None
        write_legend(out, key, used, unmatched, biome, S, ppst, edge_words, base_col, texkey.style(key_doc))
        if unmatched:
            fails.append('%d material(s) match no slot' % len(unmatched))
        clash = key_clashes(key, only_slots=set(used), arrows=bool(arrows), stripes=bool(unmatched))
        for c in clash:
            print('KEY CLASH:', c)
        if clash:
            fails.append('%d key colour clash(es) on this template  -> FIX: a new key in the texture key, then re-draw every '
                         'template that uses the old one' % len(clash))
        sides, n_tilt = len(arrows), sum(tilted.values())
        bad = {o: n for o, n in sorted(tilted.items()) if o not in allow_tilted}
        ok = sorted(o for o in tilted if o in allow_tilted)
        print('upright: %d of %d side faces have up pointing up on the template%s%s' % (sides - n_tilt, sides,
              ' (%d tilted on accepted objects: %s)' % (n_tilt - sum(bad.values()), ', '.join(ok)) if ok else '',
              '' if not bad else '  -> FIX (%s): rotate the islands upright first (UV > Align Rotation, Geometry, Z; then Pack Islands '
              'without rotation), or --allow-tilted <Name> when it is tilted on purpose. An image model does not follow arrows: it paints '
              '"vertical" as up the picture.' % ', '.join('%s %d' % on for on in bad.items())))
        if bad:
            fails.append('%d tilted side face(s) on %s' % (sum(bad.values()), ', '.join(bad)))
    for n, c in counts.items():                    # the record `uv_health.py check <saved.glb> --counts` reads
        c.update({k: v for k, v in health['pieces'].get(n, {}).items() if k != 'triangles'})
        c['band_px'] = bands.get(n)
    import hashlib
    json.dump({'reader': 'blender', 'source': os.path.basename(src), 'source_sha256': hashlib.sha256(open(src, 'rb').read()).hexdigest(),
               'size': S, 'only': only, 'edge_mode': edge_mode, 'priority_marks': n_prio, 'px_per_stud': round(ppst, 2),
               'pieces': counts, 'result': 'FAIL' if fails else 'PASS', 'fails': fails},
              open(os.path.splitext(out)[0] + '-guide.json', 'w', encoding='utf-8'), indent=1)
    print('uv_guide: FAIL (%s)' % '; '.join(fails) if fails else 'uv_guide: PASS')
    sys.exit(1 if fails else 0)


def edge_words_for(mode, bands, n_prio):
    """The painter's words for the edges, by the owner's answer. `none`: no accents at all. `worn`: edge-words.txt as it is.
    `match`: the same, held to what the reference shows. Measured band widths and the priority marks are added."""
    if mode == 'none':
        return ('THE EDGES: no painted edge accents. Carry each area\'s colour plainly up to its edge and across every corner: '
                'no lighter rims, no darker folds, no outlines.')
    words = open(EDGE_WORDS_FILE, encoding='utf-8').read().strip()
    if mode == 'match':
        words += (' MATCH THE REFERENCE: the edge wear must look like the concept\'s own (how wide it is, how often it breaks, '
                  'where there is none); add no wear the concept does not show.')
    if bands:
        lo, hi = min(bands.values()), max(bands.values())
        words += (' Measured against the reference: the worn band is about %s pixels wide on this sheet; keep the wear inside the '
                  'band drawn, with gaps and changes of pressure.' % (lo if lo == hi else '%d to %d' % (lo, hi)))
    if n_prio:
        words += (' A TEAL band marks an end, a tip or a small face that must not be left unpainted: paint it fully as its own '
                  'material, right up to its edge. Never copy the teal itself.')
    return words


IVORY, NAVY, TEAL = (0.96, 0.93, 0.84), (0.13, 0.17, 0.45), (0.05, 0.62, 0.58)


def edge_marks(ob, me, uv, S, marks, half, prio_group):
    """The model's real corners, for the edge guide: ivory where an edge sticks out and catches the light, navy where it folds
    into shadow. An edge counts when its two faces turn 60 degrees or more, or 15 or more where one face is a NARROW strip (a
    bevel of about 0.08 to 0.15 studs). A round barrel's wide side faces turn 30 degrees each and are NOT corners, so they
    stay unmarked (no stripes down a barrel). Inward folds are drawn NAVY, never red: red in a picture an image model copies
    from risks red streaks in the painting."""
    import math
    mw = ob.matrix_world
    size = max(ob.dimensions) or 1.0
    narrow = min(0.25, 0.08 * size)
    faces_of = {}
    for poly in me.polygons:
        idx = list(poly.loop_indices)
        for k, li in enumerate(idx):
            faces_of.setdefault(me.loops[li].edge_index, []).append((poly.index, li, idx[(k + 1) % len(idx)]))
    rot = mw.to_3x3()
    gi = ob.vertex_groups[prio_group].index if prio_group in ob.vertex_groups else None
    prio = set() if gi is None else {v.index for v in me.vertices if any(g.group == gi and g.weight > 0 for g in v.groups)}
    px = lambda li: np.array(uv[li].uv[:]) * (S - 1)
    for ei, fl in faces_of.items():
        ev = me.edges[ei].vertices
        if prio and ev[0] in prio and ev[1] in prio:   # a priority edge: marked whatever its angle, an open end too
            for _, a, b in fl:
                marks.append((px(a), px(b), 'prio', half + 1))
            continue
        if len(fl) != 2:
            continue
        (p1, a1, b1), (p2, a2, b2) = fl
        P1, P2 = me.polygons[p1], me.polygons[p2]
        n1, n2 = (rot @ P1.normal).normalized(), (rot @ P2.normal).normalized()
        ang = math.degrees(n1.angle(n2, 0.0))
        if ang < 15:
            continue
        v0, v1 = (mw @ me.vertices[i].co for i in me.edges[ei].vertices)
        L = (v1 - v0).length or 1e-6
        w1 = P1.area * (abs(rot.determinant()) ** (2 / 3)) / L
        w2 = P2.area * (abs(rot.determinant()) ** (2 / 3)) / L
        if ang < 60 and min(w1, w2) >= narrow:
            continue
        convex = ((mw @ P2.center) - (mw @ P1.center)).dot(n1) < 0
        for a, b in ((a1, b1), (a2, b2)):          # both sides of a seam get the mark
            marks.append((px(a), px(b), 'out' if convex else 'in', half))


def write_edge_guide(out, cover, marks, S):
    """<out>-edges.png: the same layout, islands plain grey (no border lines: an image model copies dark borders), every real corner
    a band as wide as its piece's measured wear, ivory if it sticks out, navy if it folds in, teal where it must be painted.
    Priority marks are drawn last, so nothing covers them. Returns how many there are."""
    g = np.full((S, S, 3), 0.28, dtype=np.float32)
    g[cover > 0] = 0.62
    n_out = n_in = n_prio = 0
    for a, b, kind, w in sorted(marks, key=lambda m: m[2] == 'prio'):
        col = {'out': IVORY, 'in': NAVY, 'prio': TEAL}[kind]
        n_out += kind == 'out'
        n_in += kind == 'in'
        n_prio += kind == 'prio'
        n = int(np.linalg.norm(b - a) * 1.5) + 2
        for t in np.linspace(0, 1, n):
            q = np.round(a + (b - a) * t).astype(int)
            ya, yb = min(max(0, q[1] - w), S), min(max(0, q[1] + w + 1), S)
            xa, xb = min(max(0, q[0] - w), S), min(max(0, q[0] + w + 1), S)
            if ya < yb and xa < xb:
                g[ya:yb, xa:xb] = col
    im = bpy.data.images.new('edge_guide', S, S, alpha=True)
    im.pixels.foreach_set(np.concatenate([g, np.ones((S, S, 1), np.float32)], axis=2).ravel())
    im.filepath_raw = os.path.splitext(out)[0] + '-edges.png'
    im.file_format = 'PNG'
    im.save()
    print('edge guide: %d outward (ivory), %d inward (navy) and %d priority (teal) marks -> %s' % (n_out, n_in, n_prio, im.filepath_raw))
    return n_prio


def write_legend(out, key, used, unmatched, biome, S, ppst=0.0, edge_words=None, base_col=None, style=texkey.STYLE):
    base = os.path.splitext(out)[0]
    rows = [s for s in key if s in used]
    paint_col = lambda s: texkey.colour(key[s], biome, base_col)
    lines = ['Paint this unwrapped texture template (the attached picture), %s.' % style.rstrip('.'),
             'It is a COLOUR-BY-NUMBER template: every flat colour area is one material. Paint each area ONLY as its material below, filling it edge to edge.',
             'Keep every outline and every area exactly where it is: never move, rotate, resize or merge areas. The mid grey #7F7F7F is unused: leave it grey.',
             'No text, letters or numbers. No shadows baked from a light direction.',
             'The small white arrows point UP on the real object (every piece is already turned upright). They are guides only: paint over them.',
             'The thin dark lines are only the borders between areas: never paint them as lines, cracks, seams or outlines.']
    if ppst > 0:                                   # one scale for the whole building, so strokes and stones match from piece to piece
        lines.append('Scale: one stud (a Roblox character is about 5 studs tall) is about %d pixels in this picture. Paint every '
                     'detail at its real size for that scale.' % round(ppst))
    lines.append('')
    for s in rows:
        k = key[s]
        lines.append('- every %s area is %s: %s, base colour about %s.' % (k['key'], s.upper(), k['paint'], paint_col(s)))
    if edge_words:                                 # --edge-guide: what its ivory and navy bands mean (edge-words.txt)
        lines += ['', edge_words]
    open(base + '-prompt.txt', 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    # legend picture
    h = 40 * (len(rows) + len(unmatched) + 1)
    W = 900
    leg = np.ones((h, W, 3), np.float32)
    for r, s in enumerate(rows):
        leg[r * 40 + 6:r * 40 + 34, 6:70] = hexrgb(key[s]['key'])
        leg[r * 40 + 6:r * 40 + 34, 76:140] = hexrgb(paint_col(s))
    im = bpy.data.images.new('legend', W, h, alpha=True)
    rgba = np.concatenate([leg[::-1], np.ones((h, W, 1), np.float32)], axis=2)
    im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw = base + '-legend.png'
    im.file_format = 'PNG'
    im.save()
    with open(base + '-legend.txt', 'w', encoding='utf-8') as f:
        f.write('row: key colour | %s colour | slot | faces\n' % biome)
        for s in rows:
            f.write('%s | %s | %s | %d\n' % (key[s]['key'], paint_col(s), s, used[s]))
        for u, n in unmatched.items():
            f.write('NO SLOT: %s (%d faces): rename the material slot_<name>\n' % (u, n))
    print('colour by number: %d slots used, %d unmatched material(s) -> %s-prompt.txt, -legend.png' % (len(rows), len(unmatched), base))
    for u in unmatched:
        print('  NO SLOT:', u)


if __name__ == '__main__':
    main()
