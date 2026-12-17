"""Is every face of the SAVED model ready to hold paint, and did the paint reach it?

A painting can pass texture_check on the flat sheet and still sit stretched or patchy on the model. This tool reads the model
the way the game will get it, the saved .glb, with no Blender, and stops the paint before a picture call is wasted.

Think of a sewing pattern: the model's skin cut open and laid flat on one sheet. `check` reads the pattern for faults before any
paint; `cover` lays the real model's wire over the finished painting and finds the pieces that got none; `bound` reopens the
saved file and reads which pictures are really attached.

    python uv_health.py check <asset.glb> [--only A,B] [--cards A,B] [--tiled A,B] [--size 1024] [--pad 4] [--template tpl.png]
                              [--counts earlier.json] [--rings rings.png] [--heat heat.png] [--json out.json]
    python uv_health.py cover <asset.glb> <painted.png> [--template tpl.png] [--only A,B] [--cards A,B] [--tiled A,B] [--size 1024]
                              [--wire wire.png] [--json out.json]
    python uv_health.py bound <asset.glb> [--only A,B] [--expect color,normal,rough,metal] [--json out.json]

One run is ONE SHEET: the pieces that share one painting (--only names them, as uv_guide.py's --only does; none = every mesh).

check (before any picture call; the last line is `uv_health: PASS` or `uv_health: FAIL (<reasons>)`, exit 1 on a FAIL):
- NO UVS: a piece with no UV map cannot be painted;
- OFF THE SHEET: a face mapped outside the 0-1 square gets its paint from nowhere, or from the far side;
- NO ROOM: a face with real size on the model and zero size on the sheet;
- ON TOP OF EACH OTHER: two different pieces, or two faces of one piece, mapped to the same place, so one painting lands on
  both. TRUE COPIES (the same UVs, the same size: five identical windows) share one painting and are listed as repeats; a
  SCALED copy sharing a painting fails (its strokes come out bigger or smaller: 1.25 times is the limit). --cards names the
  see-through leaf, grass and flower cards, the one kind of piece whose faces reuse a picture on purpose: their reuse is counted
  and written down, never failed;
  --tiled names the pieces whose paint is ONE SEAMLESS PICTURE REPEATED on purpose (a trunk's bark, a long wall's brick): they
  are not on this sheet at all, so their place is not judged; their repeats and pixels per stud are written down, and their
  squashing and faces with no room still fail;
- NO ROOM BETWEEN ISLANDS: two islands closer than --pad pixels bleed into each other (default: 4 px at 1024, 2 at 512);
- SQUASHED: more than 10% of a piece's surface mapped over twice as long one way as the other, so a painted circle wraps as an
  oval (--heat draws it; --rings writes a ring test picture to put on the model with paint_look.py and look at);
- NOT THIS MESH (--template): the template uv_guide.py drew does not lie on this file's faces: it was drawn from another mesh
  (a bevel added after, a modifier not applied);
- CHANGED SINCE (--counts): the pieces' triangle counts and UVs against an earlier `--json`, or against the `<out>-guide.json`
  uv_guide.py wrote with the template (the mesh must not change after its template is drawn).
Warned, never failed: islands under 36 px (a tip or an end cap too small to hold a stroke: give it room or a bigger sheet), and
a piece whose pixels per stud are over twice off the sheet's middle.

cover (after painting, on the UNTOUCHED first result): every island of the saved mesh must have paint. An island fails when half
or more of its pixels are still the template's flat fill (--template), see-through, or (with no template) flat unused grey.
--wire writes the painting with the saved mesh's wire over it, the unpainted islands in red: READ IT, the numbers find a missed
island, only eyes find a seam whose two sides disagree.

bound (after the export): each piece's material and the pictures really attached to it in the saved file. --expect (default
color) fails any piece missing one: color is the base colour picture, normal the bump picture, rough and metal the one picture
that carries both.

The limits are starting numbers (STRETCH, SCALE_OFF, SMALL_ISLAND, UNPAINTED below): change them for your assets.
uv_guide.py imports health() from here, so the same maths stops a template before it is drawn (one home for the maths).
"""
import json
import os
import struct
import sys

import numpy as np

STRETCH_WARN, STRETCH_FAIL, STRETCH_SHARE = 1.5, 2.0, 0.10   # long side over short side of the 3D -> sheet map; the share of a piece's surface
SCALE_OFF = 1.25                                   # a copy sharing a painting may differ this much in size, no more
SMALL_ISLAND = 36                                  # px: a 6 x 6 island is the least that holds a brush stroke
DENSITY_OFF = 2.0                                  # a piece's pixels per stud against the sheet's middle (warn)
UNPAINTED = 0.5                                    # the share of an island's pixels with no paint that fails it
SAME, GREY = 12, 3                                 # 0-255: how near the template's fill, and how near flat #808080, counts as no paint
TEMPLATE_OFF = 0.005                               # the share of the mesh's area a template may miss before it is "another mesh"

_DT = {5120: '<i1', 5121: '<u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
_N = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
_NORM = {5120: 127.0, 5121: 255.0, 5122: 32767.0, 5123: 65535.0}


# ---------------------------------------------------------------- reading a saved .glb (no Blender) ----------------------------

def read_glb(path):
    raw = open(path, 'rb').read()
    if raw[:4] != b'glTF':
        raise ValueError('%s is not a .glb (a .gltf with side files or a .blend is not read here: export a .glb)' % path)
    off, doc, binc = 12, None, b''
    while off + 8 <= len(raw):
        n, kind = struct.unpack_from('<II', raw, off)
        off += 8
        if kind == 0x4E4F534A:
            doc = json.loads(raw[off:off + n].decode('utf-8'))
        elif kind == 0x004E4942:
            binc = raw[off:off + n]
        off += n
    if doc is None:
        raise ValueError('%s holds no JSON chunk' % path)
    return doc, binc


def _accessor(doc, binc, i):
    a = doc['accessors'][i]
    if 'sparse' in a or 'bufferView' not in a:
        raise ValueError('a sparse accessor is not read here')
    dt, n = np.dtype(_DT[a['componentType']]), _N[a['type']]
    bv = doc['bufferViews'][a['bufferView']]
    start = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    stride = bv.get('byteStride') or dt.itemsize * n
    if stride == dt.itemsize * n:
        arr = np.frombuffer(binc, dtype=dt, count=a['count'] * n, offset=start).reshape(a['count'], n)
    else:
        arr = np.stack([np.frombuffer(binc, dtype=dt, count=n, offset=start + k * stride) for k in range(a['count'])])
    if a.get('normalized') and a['componentType'] in _NORM:
        return arr.astype(np.float64) / _NORM[a['componentType']]
    return arr


def _local(node):
    if 'matrix' in node:
        return np.array(node['matrix'], float).reshape(4, 4).T
    m = np.eye(4)
    if 'rotation' in node:
        x, y, z, w = node['rotation']
        m[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    if 'scale' in node:
        m[:3, :3] = m[:3, :3] * np.array(node['scale'], float)[None, :]
    if 'translation' in node:
        m[:3, 3] = node['translation']
    return m


def pieces_of(path, only=None):
    """Every mesh in the saved file as a piece: name, its triangles' UVs (T,3,2; v counted down from the top, as a saved picture's
    rows are) and world places (T,3,3), the glTF mesh it is a copy of, its materials, and how many triangles have no UVs."""
    doc, binc = read_glb(path)
    nodes = doc.get('nodes', [])
    roots = doc['scenes'][doc.get('scene', 0)]['nodes'] if doc.get('scenes') else list(range(len(nodes)))
    out, seen = [], set()

    def walk(i, parent):
        node = nodes[i]
        world = parent @ _local(node)
        if 'mesh' in node:
            mesh = doc['meshes'][node['mesh']]
            name = node.get('name') or mesh.get('name') or 'node%d' % i
            seen.add(name)
            if only is None or name in only:
                uvs, poss, mats, no_uv = [], [], [], 0
                for prim in mesh.get('primitives', []):
                    if prim.get('mode', 4) != 4 or 'POSITION' not in prim.get('attributes', {}):
                        continue
                    pos = _accessor(doc, binc, prim['attributes']['POSITION']).astype(np.float64)
                    idx = (_accessor(doc, binc, prim['indices']).astype(np.int64).ravel() if 'indices' in prim
                           else np.arange(len(pos)))
                    idx = idx[:len(idx) // 3 * 3].reshape(-1, 3)
                    if 'skin' not in node:             # a skinned mesh is saved in its bind pose: its node's own move is not used
                        pos = pos @ world[:3, :3].T + world[:3, 3]
                    mats.append(prim.get('material'))
                    if 'TEXCOORD_0' in prim['attributes']:
                        uv = _accessor(doc, binc, prim['attributes']['TEXCOORD_0']).astype(np.float64)
                        uvs.append(uv[idx])
                        poss.append(pos[idx])
                    else:
                        no_uv += len(idx)
                out.append({'name': name, 'mesh': node['mesh'], 'materials': mats, 'no_uv': no_uv,
                            'uv': np.concatenate(uvs) if uvs else np.zeros((0, 3, 2)),
                            'pos': np.concatenate(poss) if poss else np.zeros((0, 3, 3))})
        for c in node.get('children', []):
            walk(c, world)

    for r in roots:
        walk(r, np.eye(4))
    missing = sorted(set(only) - seen) if only else []
    return doc, binc, out, missing


# ---------------------------------------------------------------- the maths (numpy only: Blender's Python runs it too) ---------

def _area_uv(uv):
    a, b, c = uv[:, 0], uv[:, 1], uv[:, 2]
    return 0.5 * np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]))


def _area_3d(pos):
    return 0.5 * np.linalg.norm(np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0]), axis=1)


def stretch(uv_px, pos):
    """Per triangle: how unevenly the model's surface is mapped onto the sheet. Lay the triangle flat in its own plane (studs) and
    read the map to the sheet (pixels) as a 2 x 2 matrix; its two principal scales are the pixels per stud along the most and the
    least stretched directions. Returns (ratio long/short, pixels per stud as their middle). A ratio of 1 keeps a circle round."""
    e1, e2 = pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0]
    l1 = np.linalg.norm(e1, axis=1)
    nrm = np.cross(e1, e2)
    ln = np.linalg.norm(nrm, axis=1)
    ok = (l1 > 1e-12) & (ln > 1e-14)
    x = e1 / np.maximum(l1, 1e-12)[:, None]
    y = np.cross(nrm / np.maximum(ln, 1e-14)[:, None], x)
    bx, cx, cy = l1, (e2 * x).sum(1), (e2 * y).sum(1)
    det = np.where(ok & (np.abs(bx * cy) > 1e-14), bx * cy, 1.0)
    d1, d2 = uv_px[:, 1] - uv_px[:, 0], uv_px[:, 2] - uv_px[:, 0]
    j11, j12 = d1[:, 0] * cy / det, (-d1[:, 0] * cx + d2[:, 0] * bx) / det
    j21, j22 = d1[:, 1] * cy / det, (-d1[:, 1] * cx + d2[:, 1] * bx) / det
    fro, dj = j11 ** 2 + j12 ** 2 + j21 ** 2 + j22 ** 2, j11 * j22 - j12 * j21
    disc = np.sqrt(np.maximum(fro ** 2 - 4 * dj ** 2, 0))
    s1, s2 = np.sqrt(np.maximum((fro + disc) / 2, 0)), np.sqrt(np.maximum((fro - disc) / 2, 0))
    good = ok & (s2 > 1e-9)
    return np.where(good, s1 / np.maximum(s2, 1e-9), np.inf), np.where(good, np.sqrt(np.abs(dj)), 0.0)


def islands(uv):
    """Which triangles hang together on the sheet: two triangles are one island when they share a UV corner. Returns an island
    number per triangle, 0..K-1."""
    T = len(uv)
    if T == 0:
        return np.zeros(0, np.int64), 0
    _, corner = np.unique(np.round(uv.reshape(-1, 2) * 100000).astype(np.int64), axis=0, return_inverse=True)
    corner = corner.reshape(T, 3)
    parent = list(range(int(corner.max()) + 1))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b, c in corner.tolist():
        ra, rb, rc = find(a), find(b), find(c)
        if rb != ra:
            parent[rb] = ra
        if rc != ra:
            parent[find(rc)] = ra
    roots = np.array([find(a) for a in corner[:, 0].tolist()])
    _, isl = np.unique(roots, return_inverse=True)
    return isl, int(isl.max()) + 1


def raster(uv_px, piece_of, S):
    """Draw every triangle's inside onto an S x S grid of pixel centres. Returns the map of which triangle owns each pixel (-1 =
    none), the pixels where two faces of ONE piece lie on top of each other (per piece), and those shared by two pieces (per pair)."""
    tri_map = np.full((S, S), -1, np.int32)
    same, cross = {}, {}
    lo = np.floor(uv_px.min(1)).astype(np.int64)
    hi = np.ceil(uv_px.max(1)).astype(np.int64)
    for t in range(len(uv_px)):
        x0, y0, x1, y1 = max(0, lo[t, 0]), max(0, lo[t, 1]), min(S - 1, hi[t, 0]), min(S - 1, hi[t, 1])
        if x1 < x0 or y1 < y0:
            continue
        (ax, ay), (bx, by), (cx, cy) = uv_px[t]
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        w1 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
        w2 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
        inside = (w1 > 0) & (w2 > 0) & (1 - w1 - w2 > 0)   # strict: a pixel on a shared edge belongs to neither, so neighbours never "overlap"
        if not inside.any():
            continue
        blk = tri_map[y0:y1 + 1, x0:x1 + 1]
        prev = blk[inside]
        hit = prev[prev >= 0]
        if len(hit):
            me = int(piece_of[t])
            owners = piece_of[hit]
            n_same = int((owners == me).sum())
            if n_same:
                same[me] = same.get(me, 0) + n_same
            for q in np.unique(owners[owners != me]).tolist():
                k = (min(q, me), max(q, me))
                cross[k] = cross.get(k, 0) + int((owners == q).sum())
        blk[inside] = t
    return tri_map, same, cross


def too_close(isl_map, pad):
    """Pairs of different islands with fewer than `pad` empty pixels between them -> {(island a, island b): the gap found}."""
    S, pairs = isl_map.shape[0], {}
    big = int(isl_map.max()) + 2
    for dy in range(0, pad + 1):
        for dx in range(-pad, pad + 1):
            if dy == 0 and dx <= 0:
                continue
            a = isl_map[0:S - dy, max(0, -dx):S - max(0, dx)]
            b = isl_map[dy:S, max(0, dx):S - max(0, -dx)]
            m = (a >= 0) & (b >= 0) & (a != b)
            if not m.any():
                continue
            gap = max(abs(dx), dy) - 1
            keys = np.unique(np.minimum(a[m], b[m]).astype(np.int64) * big + np.maximum(a[m], b[m]))
            for k in keys.tolist():
                pair = (k // big, k % big)
                pairs[pair] = min(pairs.get(pair, 99), gap)
    return pairs


def erode(mask, n):
    m = mask.copy()
    for _ in range(n):
        k = m.copy()
        k[1:, :] &= m[:-1, :]
        k[:-1, :] &= m[1:, :]
        k[:, 1:] &= m[:, :-1]
        k[:, :-1] &= m[:, 1:]
        k[0, :] = k[-1, :] = False
        k[:, 0] = k[:, -1] = False
        m = k
    return m


def _wmedian(v, w):
    if len(v) == 0 or w.sum() <= 0:
        return 0.0
    o = np.argsort(v)
    c = np.cumsum(w[o])
    return float(v[o][np.searchsorted(c, c[-1] / 2.0)])


def default_pad(S):
    return max(2, S // 256)


def _shape(uv):
    """A piece's place on the sheet in numbers any reader agrees on (Blender's mesh and the saved file triangulate and order
    their faces differently, so a fingerprint of the raw UVs only compares two readings by ONE reader): the share of the sheet
    it covers and its bounding box."""
    if len(uv) == 0:
        return {'uv_area': 0.0, 'uv_box': None}
    return {'uv_area': round(float(_area_uv(uv).sum()), 6),
            'uv_box': [round(float(v), 4) for v in (*uv.reshape(-1, 2).min(0), *uv.reshape(-1, 2).max(0))]}


def moved(now, was, same_reader):
    """Has a piece's UV layout changed between two records? One reader: the fingerprint. Two readers (a template drawn in
    Blender against the saved file): its area within 0.5% and its box within 0.002 of the sheet."""
    if same_reader:
        return now.get('uv_sha') != was.get('uv_sha')
    if not was.get('uv_box') or not now.get('uv_box'):
        return bool(was.get('uv_box')) != bool(now.get('uv_box'))
    big = max(now['uv_area'], was['uv_area'], 1e-9)
    return abs(now['uv_area'] - was['uv_area']) > 0.005 * big or max(abs(a - b) for a, b in zip(now['uv_box'], was['uv_box'])) > 0.002


def health(pieces, S=1024, pad=None, cards=(), tiled=()):
    """The pattern's faults, for one sheet. `pieces`: dicts with name, uv (T,3,2, v down from the top), pos (T,3,3), optionally
    mesh (pieces saved as copies of one mesh) and no_uv. Returns a dict: lines (what to print), fails, warns, and the maps and
    per-piece numbers the other commands and uv_guide.py use. Never prints, never exits: the caller decides."""
    pad = default_pad(S) if pad is None else pad
    cards, tiled = set(cards), set(tiled)
    lines, fails, warns = [], [], []
    names = [p['name'] for p in pieces]
    rep = {'size': S, 'pad': pad, 'pieces': {}, 'lines': lines, 'fails': fails, 'warns': warns}
    if not pieces:
        fails.append('nothing to check: no mesh')
        lines.append('pieces: none')
        return rep

    # a piece with no UVs cannot be painted at all
    bare = ['%s (%d triangles)' % (p['name'], p.get('no_uv', 0) or len(p['pos'])) for p in pieces
            if p.get('no_uv') or len(p['uv']) == 0]
    lines.append('no UVs: %s' % (', '.join(bare) if bare else 'none'))
    if bare:
        fails.append('%d piece(s) with no UV map' % len(bare))

    # tiled on purpose: one seamless picture repeated over the piece. Not on this sheet, so its place is never judged; its
    # repeats are written down, and squashing and faces with no room fail it like any piece.
    tile_rows, tile_bad = [], []
    for i, p in enumerate(pieces):
        if names[i] not in tiled or len(p['uv']) == 0:
            continue
        ratio, dens = stretch(p['uv'] * S, p['pos'])
        w = _area_3d(p['pos'])
        ok = np.isfinite(ratio)
        tot = float(w[ok].sum())
        hard = float(w[ok][ratio[ok] > STRETCH_FAIL].sum()) / tot if tot > 0 else 0.0
        flat = int(((_area_uv(p['uv'] * S) < 1e-6) & (w > 1e-10)).sum())
        span = p['uv'].reshape(-1, 2).max(0) - p['uv'].reshape(-1, 2).min(0)
        d = _wmedian(dens[ok], w[ok]) if tot > 0 else 0.0
        rep['pieces'][names[i]] = {'triangles': int(len(p['uv'])), 'tiled': True, 'tile_repeats': [round(float(v), 2) for v in span],
                                   'stretched_over_%.1f' % STRETCH_FAIL: round(hard, 4), 'px_per_stud': round(d, 2),
                                   'uv_sha': _sha(np.round(p['uv'], 5).tobytes()), **_shape(p['uv'])}
        tile_rows.append('%s: its picture repeats %.1f times across and %.1f along, %.0f px per stud at a %d px tile, %.0f%% '
                         'squashed' % (names[i], span[0], span[1], d, S, hard * 100))
        if hard > STRETCH_SHARE:
            tile_bad.append('%s %.0f%% squashed' % (names[i], hard * 100))
        if flat:
            tile_bad.append('%s %d face(s) with no room' % (names[i], flat))
    if tile_rows:
        lines.append('tiled (one picture repeated on purpose, written down): ' + '; '.join(tile_rows))
    if tile_bad:
        lines.append('tiled, at fault: ' + '; '.join(tile_bad) + '  -> FIX: unwrap the piece so the tile keeps its shape')
        fails.append('%d fault(s) on tiled pieces' % len(tile_bad))

    # true copies share one painting: the same UVs. Only the first of a group is drawn; the rest are repeats of it.
    sig, master, repeats = {}, {}, {}
    for i, p in enumerate(pieces):
        if len(p['uv']) == 0 or names[i] in tiled:
            continue
        k = (len(p['uv']), np.round(p['uv'], 5).tobytes())
        if k in sig:
            master[i] = sig[k]
            repeats.setdefault(sig[k], []).append(i)
        else:
            sig[k] = i
    a3 = [float(_area_3d(p['pos']).sum()) if len(p['pos']) else 0.0 for p in pieces]
    scaled = []
    for m, rs in repeats.items():
        for r in rs:
            lin = (a3[r] / a3[m]) ** 0.5 if a3[m] > 0 else 0.0
            if lin > SCALE_OFF or lin < 1 / SCALE_OFF:
                scaled.append('%s is %.2f times the size of %s and shares its painting' % (names[r], lin, names[m]))
    if repeats:
        lines.append('repeats (true copies share one painting): ' + '; '.join(
            '%s <- %s' % (names[m], ', '.join(names[r] for r in rs)) for m, rs in repeats.items()))
    if scaled:
        lines.append('scaled copies: ' + '; '.join(scaled) + '  -> FIX: give the scaled copy its own UV space')
        fails.append('%d scaled cop%s sharing a painting' % (len(scaled), 'y' if len(scaled) == 1 else 'ies'))

    drawn = [i for i, p in enumerate(pieces) if len(p['uv']) and i not in master and names[i] not in tiled]
    uv = np.concatenate([pieces[i]['uv'] for i in drawn]) if drawn else np.zeros((0, 3, 2))
    pos = np.concatenate([pieces[i]['pos'] for i in drawn]) if drawn else np.zeros((0, 3, 3))
    piece_of = np.concatenate([np.full(len(pieces[i]['uv']), i, np.int64) for i in drawn]) if drawn else np.zeros(0, np.int64)
    uv_px = uv * S
    au, aw = _area_uv(uv_px), _area_3d(pos)

    # off the sheet, and faces with no room
    off = (uv.min((1, 2)) < -1e-4) | (uv.max((1, 2)) > 1 + 1e-4) if len(uv) else np.zeros(0, bool)
    zero = (au < 1e-6) & (aw > 1e-10)
    for flag, title, why, fix in (
            (off, 'off the sheet', 'face(s) mapped outside the 0-1 square', 'move every island inside the square'),
            (zero, 'no room', 'face(s) with zero size on the sheet', 'unwrap them: every visible face needs its own place')):
        if flag.any():
            per = ', '.join('%s %d' % (names[i], int((flag & (piece_of == i)).sum())) for i in drawn if (flag & (piece_of == i)).any())
            lines.append('%s: %d %s (%s)  -> FIX: %s' % (title, int(flag.sum()), why, per, fix))
            fails.append('%d %s' % (int(flag.sum()), why))
        else:
            lines.append('%s: none' % title)

    # islands, numbered across the whole sheet
    isl_of = np.zeros(len(uv), np.int64)
    n_isl = 0
    for i in drawn:
        sel = piece_of == i
        loc, k = islands(uv[sel])
        isl_of[sel] = loc + n_isl
        n_isl += k
    isl_piece = np.zeros(n_isl, np.int64)
    isl_piece[isl_of] = piece_of

    tri_map, same, cross = raster(uv_px, piece_of, S)
    used = tri_map >= 0
    isl_map = np.where(used, isl_of[np.maximum(tri_map, 0)] if len(isl_of) else 0, -1)

    # on top of each other
    over = []
    for (a, b), n in sorted(cross.items(), key=lambda kv: -kv[1]):
        over.append('%s and %s share %d px' % (names[a], names[b], n))
    reuse = []
    cap = max(10, int(used.sum()) // 1000)
    for i, n in sorted(same.items(), key=lambda kv: -kv[1]):
        if names[i] in cards:
            reuse.append('%s: %d px of card faces reuse a picture area' % (names[i], n))
        elif n > cap:
            over.append('%s lies on itself over %d px' % (names[i], n))
    if over:
        lines.append('on top of each other: ' + '; '.join(over[:8]) + ('; and %d more' % (len(over) - 8) if len(over) > 8 else '')
                     + '  -> FIX: re-pack so every piece has its own place (true copies at one size may share)')
        fails.append('%d overlap(s) between or inside pieces' % len(over))
    else:
        lines.append('on top of each other: none')
    if reuse:
        lines.append('cards (reuse on purpose, written down): ' + '; '.join(reuse))

    # room between islands
    close = too_close(isl_map, pad)
    close = {k: g for k, g in close.items()
             if not (isl_piece[k[0]] == isl_piece[k[1]] and names[int(isl_piece[k[0]])] in cards)}
    if close:
        worst = sorted(close.items(), key=lambda kv: kv[1])[:6]
        lines.append('between islands: %d pair(s) closer than %d px (%s)  -> FIX: pack the islands with a wider margin, or use a '
                     'bigger sheet' % (len(close), pad, '; '.join('%s and %s %d px' % (
                         names[int(isl_piece[a])], names[int(isl_piece[b])], g) for (a, b), g in worst)))
        fails.append('%d island pair(s) closer than %d px' % (len(close), pad))
    else:
        lines.append('between islands: every gap is %d px or more' % pad)

    # squashing, pixels per stud, small islands
    ratio, dens = stretch(uv_px, pos) if len(uv) else (np.zeros(0), np.zeros(0))
    isl_px = np.bincount(isl_map[used], minlength=n_isl) if n_isl else np.zeros(0, np.int64)
    bad_stretch, mid_stretch, dens_by, small = [], [], {}, []
    for i in drawn:
        sel = (piece_of == i) & np.isfinite(ratio)
        w = aw[sel]
        tot = float(w.sum())
        hard = float(w[ratio[sel] > STRETCH_FAIL].sum()) / tot if tot > 0 else 0.0
        soft = float(w[ratio[sel] > STRETCH_WARN].sum()) / tot if tot > 0 else 0.0
        dens_by[i] = _wmedian(dens[sel], w)
        mine = np.nonzero(isl_piece == i)[0]
        tiny = int(((isl_px[mine] < SMALL_ISLAND)).sum())
        rep['pieces'][names[i]] = {'triangles': int((piece_of == i).sum()), 'islands': int(len(mine)), 'small_islands': tiny,
                                   'stretched_over_%.1f' % STRETCH_FAIL: round(hard, 4),
                                   'stretched_over_%.1f' % STRETCH_WARN: round(soft, 4),
                                   'px_per_stud': round(dens_by[i], 2),
                                   'uv_sha': _sha(np.round(pieces[i]['uv'], 5).tobytes()), **_shape(pieces[i]['uv'])}
        if hard > STRETCH_SHARE:
            bad_stretch.append('%s %.0f%%' % (names[i], hard * 100))
        elif soft > STRETCH_SHARE:
            mid_stretch.append('%s %.0f%%' % (names[i], soft * 100))
        if tiny and names[i] not in cards:
            small.append('%s %d' % (names[i], tiny))
    for i in master:
        rep['pieces'][names[i]] = {'triangles': int(len(pieces[i]['uv'])), 'repeat_of': names[master[i]],
                                   'uv_sha': _sha(np.round(pieces[i]['uv'], 5).tobytes()), **_shape(pieces[i]['uv'])}
    if bad_stretch:
        lines.append('squashed: over %.0f%% of the surface mapped more than %.1f times longer one way than the other on %s  -> FIX: '
                     'unwrap those parts again (cut a seam, or unwrap the curve as a strip); a painted circle wraps as an oval there'
                     % (STRETCH_SHARE * 100, STRETCH_FAIL, ', '.join(bad_stretch)))
        fails.append('%d piece(s) squashed on the sheet' % len(bad_stretch))
    else:
        lines.append('squashed: none over the limit (%.0f%% of a piece past %.1f)%s' % (
            STRETCH_SHARE * 100, STRETCH_FAIL, '' if not mid_stretch else '; mildly, past %.1f: %s' % (STRETCH_WARN, ', '.join(mid_stretch))))
    if mid_stretch:
        warns.append('mild squashing on %s' % ', '.join(mid_stretch))
    if dens_by:
        vals = np.array([v for v in dens_by.values() if v > 0])
        mid = float(np.median(vals)) if len(vals) else 0.0
        offd = ['%s %.0f' % (names[i], v) for i, v in dens_by.items() if mid > 0 and v > 0 and (v > mid * DENSITY_OFF or v < mid / DENSITY_OFF)]
        lines.append('pixels per stud: %.0f in the middle%s' % (mid, '' if not offd else '; far off it: ' + ', '.join(offd)
                     + ' (the same brush comes out a different size there)'))
        rep['px_per_stud'] = round(mid, 2)
        if offd:
            warns.append('pixels per stud far off the middle on %s' % ', '.join(o.rsplit(' ', 1)[0] for o in offd))
    if small:
        lines.append('small islands: under %d px on %s: a tip or an end cap that small holds no stroke; give it room or a bigger '
                     'sheet (cover will say whether it got paint)' % (SMALL_ISLAND, ', '.join(small)))
        warns.append('islands under %d px on %s' % (SMALL_ISLAND, ', '.join(s.rsplit(' ', 1)[0] for s in small)))
    else:
        lines.append('small islands: none under %d px' % SMALL_ISLAND)

    rep.update({'tri_map': tri_map, 'isl_map': isl_map, 'isl_of': isl_of, 'isl_piece': isl_piece, 'isl_px': isl_px,
                'ratio': ratio, 'uv_px': uv_px, 'piece_of': piece_of, 'names': names, 'n_islands': n_isl,
                'repeats': {names[m]: [names[r] for r in rs] for m, rs in repeats.items()}})
    return rep


def _sha(b):
    import hashlib
    return hashlib.sha256(b).hexdigest()[:12]


def template_off(tri_map, tpl):
    """Does the template lie on this mesh? `tpl` is uv_guide.py's picture as an (S,S,3) 0-255 array at the map's size. Returns the
    share of the mesh's pixels with no template under them, and the share of the template's used pixels with no face under them."""
    unused = np.abs(tpl.astype(np.int64) - 128).max(2) <= GREY
    mesh = tri_map >= 0
    n = max(1, int(mesh.sum()))
    return float((erode(mesh, 2) & unused).sum()) / n, float((erode(~unused, 2) & ~mesh).sum()) / n


def rings(S):
    """A ring test picture: a board of cells, a ring in each. On the model every ring must stay round."""
    cell = max(16, S // 16)
    y, x = np.mgrid[0:S, 0:S]
    r = np.hypot((x % cell) - cell / 2 + 0.5, (y % cell) - cell / 2 + 0.5)
    img = np.where((((x // cell) + (y // cell)) % 2 == 0)[..., None], (236, 234, 224), (188, 200, 216)).astype(np.uint8)
    img[np.abs(r - 0.32 * cell) < max(1.5, cell * 0.06)] = (38, 40, 62)
    img[r < max(1.5, cell * 0.05)] = (200, 60, 50)
    return img


def heat(rep):
    """The sheet, each face coloured by how squashed it is: green keeps a circle round, yellow is 1.5, red is 2 or more."""
    tri_map, ratio = rep['tri_map'], rep['ratio']
    img = np.full(tri_map.shape + (3,), 128, np.uint8)
    used = tri_map >= 0
    r = np.clip(np.where(np.isfinite(ratio), ratio, 9.0), 1.0, 2.0)[tri_map[used]]
    t = np.clip((r - 1.25) / 0.75, 0, 1)[:, None]
    lo, mid, hi = np.array((60, 170, 90.0)), np.array((235, 200, 60.0)), np.array((215, 50, 45.0))
    img[used] = np.where(t < 0.33, lo + (mid - lo) * (t / 0.33), mid + (hi - mid) * ((t - 0.33) / 0.67)).astype(np.uint8)
    return img


# ---------------------------------------------------------------- the commands (Pillow from here on) ---------------------------

def _load(path, S):
    from PIL import Image
    im = Image.open(path)
    rgba = np.asarray(im.convert('RGBA').resize((S, S), Image.LANCZOS if im.size != (S, S) else Image.NEAREST))
    return rgba[..., :3].astype(np.int64), rgba[..., 3], im.size


def _save(arr, path):
    from PIL import Image
    Image.fromarray(arr.astype(np.uint8)).save(path)


def _args(a, flags):
    out, pos, i = {}, [], 0
    while i < len(a):
        if a[i] in flags:
            out[a[i]] = a[i + 1]
            i += 2
        elif a[i].startswith('--'):
            print('unknown option %s' % a[i])
            sys.exit(2)
        else:
            pos.append(a[i])
            i += 1
    return out, pos


def _names(v):
    return [n for n in v.split(',') if n] if v else None


def _finish(tool, fails, warns, js, rep):
    if js:
        keep = {k: v for k, v in rep.items() if not isinstance(v, np.ndarray) and k not in ('lines', 'names')}
        keep.update({'result': 'FAIL' if fails else 'PASS', 'fails': fails, 'warns': warns})
        json.dump(keep, open(js, 'w', encoding='utf-8'), indent=1)
    for w in warns:
        print('WARN', w)
    print('%s: %s' % (tool, 'FAIL (%s)' % '; '.join(fails) if fails else 'PASS'))
    sys.exit(1 if fails else 0)


def _sheet(path, o):
    only, cards, tiled = _names(o.get('--only')), _names(o.get('--cards')) or [], _names(o.get('--tiled')) or []
    S = int(o.get('--size', 1024))
    doc, binc, pieces, missing = pieces_of(path, only)
    rep = health(pieces, S, int(o['--pad']) if '--pad' in o else None, cards, tiled)
    if missing:
        rep['fails'].append('no piece named %s in the file' % ', '.join(missing))
    print('pieces: %d on this sheet (%s), size %d' % (len(pieces), ', '.join(
        '%s %d' % (p['name'], len(p['uv']) + p.get('no_uv', 0)) for p in pieces[:12]) + (', ...' if len(pieces) > 12 else ''), S))
    return doc, binc, pieces, rep, S


def cmd_check(a):
    o, pos = _args(a, ('--only', '--cards', '--tiled', '--size', '--pad', '--template', '--counts', '--rings', '--heat', '--json'))
    doc, binc, pieces, rep, S = _sheet(pos[0], o)
    rep['reader'] = 'glb'                              # which reader wrote this record: see moved()
    for ln in rep['lines']:
        print(ln)
    fails, warns = rep['fails'], rep['warns']
    if '--template' in o and 'tri_map' in rep:
        tpl, _, _ = _load(o['--template'], S)
        bare, loose = template_off(rep['tri_map'], tpl)
        rep['template'] = {'faces_with_no_template': round(bare, 4), 'template_with_no_face': round(loose, 4)}
        bad = bare > TEMPLATE_OFF or loose > TEMPLATE_OFF
        print('template: %.1f%% of the mesh has no template under it, %.1f%% of the template has no face under it%s' % (
            bare * 100, loose * 100, '' if not bad else '  -> FIX: the template was drawn from another mesh (a bevel or a modifier '
            'came after): draw it again from this file'))
        if bad:
            fails.append('the template does not lie on this mesh')
    if '--counts' in o:
        old_doc = json.load(open(o['--counts'], encoding='utf-8'))
        old, same_reader = old_doc.get('pieces', {}), old_doc.get('reader', 'glb') == 'glb'
        diff = []
        for n, was in old.items():
            now = rep['pieces'].get(n)
            if now is None:
                diff.append('%s is gone' % n)
            elif now['triangles'] != was['triangles']:
                diff.append('%s had %d triangles, has %d' % (n, was['triangles'], now['triangles']))
            elif moved(now, was, same_reader):
                diff.append('%s has other UVs' % n)
        diff += ['%s is new' % n for n in rep['pieces'] if n not in old]
        print('changed since %s: %s' % (os.path.basename(o['--counts']), '; '.join(diff) if diff else 'nothing')
              + ('  -> FIX: the mesh changed after its template was drawn: draw the template again, then paint' if diff else ''))
        if diff:
            fails.append('%d piece(s) changed since the earlier check' % len(diff))
    if '--rings' in o:
        _save(rings(S), o['--rings'])
        print('ring test picture: %s (put it on the model with paint_look.py and look: every ring stays round)' % o['--rings'])
    if '--heat' in o and 'tri_map' in rep:
        _save(heat(rep), o['--heat'])
        print('squash map: %s (green round, yellow 1.5, red 2 or more)' % o['--heat'])
    _finish('uv_health', fails, warns, o.get('--json'), rep)


def cmd_cover(a):
    o, pos = _args(a, ('--only', '--cards', '--tiled', '--size', '--template', '--wire', '--json'))
    doc, binc, pieces, rep, S = _sheet(pos[0], o)
    fails, warns = [], []
    if 'tri_map' not in rep or rep['n_islands'] == 0:
        _finish('uv_health', ['nothing to check: no mesh with UVs'], warns, o.get('--json'), rep)
    paint, alpha, size = _load(pos[1], S)
    tpl = _load(o['--template'], S)[0] if '--template' in o else None
    if tpl is not None:
        none = np.abs(paint - tpl).max(2) <= SAME
        none &= np.abs(tpl - 128).max(2) > GREY            # the unused grey left grey is not a face left unpainted
    else:
        none = np.abs(paint - 128).max(2) <= GREY
    none |= alpha < 8
    isl_map, names, isl_piece, isl_px = rep['isl_map'], rep['names'], rep['isl_piece'], rep['isl_px']
    core = np.where(erode(isl_map >= 0, 1), isl_map, -1)   # one pixel in from every edge: the border lines are not paint
    n = rep['n_islands']
    inner = np.bincount(core[core >= 0], minlength=n)
    bare = np.bincount(core[(core >= 0) & none], minlength=n)
    edge_all = np.bincount(isl_map[isl_map >= 0], minlength=n)
    edge_bare = np.bincount(isl_map[(isl_map >= 0) & none], minlength=n)
    use_edge = inner < 9                                   # an island too thin to have an inside is judged on all its pixels
    tot = np.where(use_edge, edge_all, inner)
    share = np.where(tot > 0, np.where(use_edge, edge_bare, bare) / np.maximum(tot, 1), 0.0)
    cards = set(_names(o.get('--cards')) or [])            # a card's see-through part is not a face left unpainted
    unpainted = [i for i in range(n) if tot[i] > 0 and share[i] >= UNPAINTED and names[int(isl_piece[i])] not in cards]
    blind = [i for i in range(n) if tot[i] == 0]
    per = {}
    for i in unpainted:
        per.setdefault(names[int(isl_piece[i])], []).append(i)
    rep['cover'] = {'painted_size': list(size), 'islands': n, 'unpainted': len(unpainted), 'too_small_to_judge': len(blind),
                    'by_piece': {k: len(v) for k, v in per.items()}}
    print('painting: %s, %d x %d (read at %d)' % (os.path.basename(pos[1]), size[0], size[1], S))
    if unpainted:
        worst = sorted(unpainted, key=lambda i: -int(isl_px[i]))[:10]
        print('no paint: %d of %d islands (%s). The biggest: %s  -> FIX: strengthen those places in the guide and ask for a FOCUSED '
              'edit of them; keep this first result' % (len(unpainted), n, ', '.join('%s %d' % kv for kv in rep['cover']['by_piece'].items()),
                                                         '; '.join('%s %d px %.0f%% bare' % (names[int(isl_piece[i])], int(isl_px[i]), share[i] * 100) for i in worst)))
        fails.append('%d island(s) with no paint' % len(unpainted))
    else:
        print('no paint: none (%d islands painted)' % (n - len(blind)))
    if blind:
        by = {}
        for i in blind:
            by[names[int(isl_piece[i])]] = by.get(names[int(isl_piece[i])], 0) + 1
        print('too small to judge: %d island(s) hold no pixel at this size (%s): look at them on the model' % (
            len(blind), ', '.join('%s %d' % kv for kv in by.items())))
        warns.append('%d island(s) too small to judge' % len(blind))
    if '--wire' in o:
        from PIL import Image, ImageDraw
        im = Image.fromarray(paint.astype(np.uint8))
        d = ImageDraw.Draw(im)
        badset = set(unpainted)
        uv_px, isl_of = rep['uv_px'], rep['isl_of']
        for t in range(len(uv_px)):
            p = [tuple(q) for q in uv_px[t].tolist()]
            red = int(isl_of[t]) in badset
            d.line(p + [p[0]], fill=(255, 40, 40) if red else (0, 220, 255), width=2 if red else 1)
        im.save(o['--wire'])
        print('wire over the painting: %s (the saved mesh in blue, islands with no paint in red). READ IT: check the seams\' two '
              'sides, the tips and the end caps' % o['--wire'])
    _finish('uv_health', fails, warns, o.get('--json'), rep)


def _png_size(b):
    return (struct.unpack('>II', b[16:24]) if b[:8] == b'\x89PNG\r\n\x1a\n' else None)


def cmd_bound(a):
    o, pos = _args(a, ('--only', '--expect', '--json'))
    doc, binc, pieces, missing = pieces_of(pos[0], _names(o.get('--only')))
    expect = _names(o.get('--expect', 'color'))
    fails, rows = [], {}
    if missing:
        fails.append('no piece named %s in the file' % ', '.join(missing))

    def pic(ref):
        if not ref:
            return None
        img = doc['images'][doc['textures'][ref['index']]['source']]
        name = img.get('name') or img.get('uri') or 'picture'
        size = None
        if 'bufferView' in img:
            bv = doc['bufferViews'][img['bufferView']]
            size = _png_size(binc[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + 32])
        return '%s%s' % (name, ' %dx%d' % size if size else '')

    lacking = {e: [] for e in expect}
    for p in pieces:
        got = {'color': [], 'normal': [], 'rough': [], 'metal': []}
        mats = []
        for mi in p['materials']:
            m = doc['materials'][mi] if mi is not None else {}
            pbr = m.get('pbrMetallicRoughness', {})
            mats.append(m.get('name', '(none)'))
            got['color'].append(pic(pbr.get('baseColorTexture')))
            got['normal'].append(pic(m.get('normalTexture')))
            mr = pic(pbr.get('metallicRoughnessTexture'))
            got['rough'].append(mr)
            got['metal'].append(mr)
        rows[p['name']] = {'uvs': len(p['uv']) > 0 and not p['no_uv'], 'materials': mats,
                           **{k: sorted({v for v in vs if v}) for k, vs in got.items()}}
        for e in expect:
            if e in got and (not got[e] or any(v is None for v in got[e])):
                lacking[e].append(p['name'])
        if not rows[p['name']]['uvs']:
            lacking.setdefault('uvs', []).append(p['name'])
        print('%-22s uvs %-3s  %s  colour: %s  normal: %s  rough+metal: %s' % (
            p['name'][:22], 'yes' if rows[p['name']]['uvs'] else 'NO', '/'.join(mats)[:30],
            ', '.join(rows[p['name']]['color']) or '-', ', '.join(rows[p['name']]['normal']) or '-',
            ', '.join(rows[p['name']]['rough']) or '-'))
    for e, who in lacking.items():
        if who:
            fails.append('%d piece(s) with no %s%s (%s)' % (len(who), e, '' if e == 'uvs' else ' picture attached',
                                                            ', '.join(who[:6]) + (', ...' if len(who) > 6 else '')))
    if not pieces:
        fails.append('nothing to check: no mesh')
    _finish('uv_health', fails, [], o.get('--json'), {'pieces': rows, 'expect': expect})


def main(a):
    cmds = {'check': cmd_check, 'cover': cmd_cover, 'bound': cmd_bound}
    if not a or a[0] not in cmds or len(a) < 2:
        print(__doc__)
        sys.exit(2)
    cmds[a[0]](a[1:])


if __name__ == '__main__':
    main(sys.argv[1:])
