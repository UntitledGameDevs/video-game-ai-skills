"""The relief pass: an image model paints a height map over an approved texture sheet, and this tool turns it into the maps
a game engine lights with.

The step: paint the colour, then send that colour sheet back and ask for a relief; the height, normal and roughness maps are
made from it.

Think of a coin rubbing: the painting says what colour each spot is, the relief says how high it stands. Roblox's
SurfaceAppearance uses the second to catch the light on every plank edge and stone joint, so a flat painted sheet reads as carved.

    python relief_maps.py prompt <folder> <name> <colour.png>
        writes <folder>/prompts/<name>.txt from relief-words.txt and prints the ONE picture call to make (an edit of the colour sheet)
    python relief_maps.py maps <colour.png> <relief.png> <out-prefix> [--template <uv_guide template.png> --key <texture key.json>]
                               [--depth 0.06] [--density 100]
        writes <out>-height.png, <out>-normal.png (OpenGL, tangent space: what Roblox expects), <out>-roughness.png,
        <out>-lit.png (the sheet flat, lit from the left, lit from the right: the highlight must move) and <out>-maps.json;
        with a template and a key, <out>-metalness.png too when a slot on the sheet is metal

The checks (last line `relief_maps: PASS` or `relief_maps: FAIL (<reasons>)`, exit 1 on a FAIL):
- ALIGNED: the relief's edges sit on the painting's edges (the best match within 12 px is at no shift, give or take 2 px);
- A RELIEF, NOT THE PAINTING IN GREY: the relief's brightness follows the painting's brightness less than 0.92 (correlation);
- NOT FLAT: the middle 90% of heights spans at least 0.2 of black to white;
- THE HIGHLIGHT MOVES: lit from the left and from the right, at least 15% of the used area changes light by more than 0.1;
- the normal tilt is reported (mean degrees over the used area; 2 to 35 is a sane range: below reads flat, above reads as noise);
- the painted lamp is reported: an image model tends to draw a relief as a lit carving (the rims facing up brighter). It is
  used as it is: dividing that lamp out blurred wood and stone into streaks when lit, the raw one read crisp and carved.
The slopes come from real sizes: --depth is how many studs black-to-white stands for (0.06: wood grain and stone joints) and
--density the sheet's pixels per stud (uv_guide.py prints it; 100 by default), so the same relief lights the same on any sheet.
Roughness: each pixel's base from its material slot (the template's key colour -> the texture key's slot -> ROUGH below; 0.75 with
no template), then 0.1 rougher in the recesses (dirt) and 0.1 smoother on the peaks (worn by hands). Starting numbers: judge
them in the engine.
Metal and roughness by the key: a slot's `rough` and `metal` in the texture key win over the starting table below (texkey.py);
metal is white on the metal map and black elsewhere, and the map is written only when the sheet has metal. Roughness is reported
over the whole used area as well as per slot. What the bumps and the shine do ON THE MODEL is measured by paint_look.py --sweep
(a flat map can pass here and still read flat on a curved piece).
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import texkey  # noqa: E402  the one reader of a texture key

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = os.path.join(HERE, 'relief-words.txt')
ROUGH = {'glass': 0.08, 'iron': 0.45, 'brass': 0.35, 'glow': 0.3, 'screen': 0.15, 'honey': 0.25, 'pickle': 0.3, 'leather': 0.6,
         'cloth': 0.92, 'burlap': 0.95, 'straw': 0.9, 'rope': 0.9, 'foliage': 0.75, 'coral': 0.7, 'cream': 0.7, 'runner': 0.9,
         'plaster': 0.9, 'brick': 0.88, 'stone': 0.85, 'floorstone': 0.8, 'coal': 0.85, 'shingle': 0.85, 'bark': 0.9,
         'timber': 0.78, 'plank': 0.78, 'darkwood': 0.72, 'endgrain': 0.85}       # starting values per slot (0 mirror, 1 chalk)
METAL = {'iron': 1.0, 'brass': 1.0}                 # starting values per slot (0 not metal, 1 bare metal); the key's `metal` wins
SHIFT, MATCH_TOL, GREY_MAX, SPAN_MIN, LAMP_MAX, MOVE_MIN = 12, 2, 0.92, 0.2, 0.08, 0.15


def lamp(rel, mask):
    """Light painted into the relief: every patch's rim (3 to 9 px inside its border) on the side facing each way. A true height map
    has its rims equally bright all round; a lit emboss has one side bright and the other dark. Returns (the brightest-facing side's
    name, how much brighter it is than the opposite side, in 0..1 of black to white)."""
    d = ndimage.distance_transform_edt(mask)
    ring = (d > 3) & (d < 9)
    if ring.sum() < 500:
        return None, 0.0
    gy, gx = np.gradient(ndimage.gaussian_filter(d, 2))
    nx, ny = -gx, -gy                                       # outward, x right, y down
    ln = np.hypot(nx, ny) + 1e-9
    nx, ny = nx / ln, ny / ln
    best = ('', 0.0)
    for name, (ax, ay) in {'up-left': (-1, -1), 'up': (0, -1), 'up-right': (1, -1), 'right': (1, 0)}.items():
        f = (nx * ax + ny * ay) / np.hypot(ax, ay)
        a, b = rel[ring & (f > 0.5)], rel[ring & (f < -0.5)]
        if len(a) > 100 and len(b) > 100:
            diff = float(a.mean() - b.mean())
            if abs(diff) > abs(best[1]):
                best = (name if diff > 0 else {'up-left': 'down-right', 'up': 'down', 'up-right': 'down-left', 'right': 'left'}[name],
                        abs(diff))
    return best


def cmd_prompt(folder, name, colour):
    os.makedirs(os.path.join(folder, 'prompts'), exist_ok=True)
    text = open(WORDS, encoding='utf-8').read().strip()
    with open(os.path.join(folder, 'prompts', name + '.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(text + '\n')
    print('prompt: %s (%d words). READ it, then make the relief with your own picture call (one call, one'
          % (os.path.join(folder, 'prompts', name + '.txt'), len(text.split())))
    print('picture: the painted sheet attached, these words), and record it with paint_record.py add.')
    print('then: python %s maps %s %s/%s-v<n>.png <out-prefix> [--template ... --key ...]'
          % (os.path.relpath(__file__).replace('\\', '/'), colour.replace('\\', '/'), folder.replace('\\', '/'), name))


def lum(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def used_mask(template, shape):
    """The UV islands: from a uv_guide template (RGBA: alpha; RGB: not the flat background colour), else everything."""
    if not template:
        return np.ones(shape, bool), None
    im = Image.open(template)
    im = im.resize((shape[1], shape[0]), Image.NEAREST)
    a = np.asarray(im.convert('RGBA')).astype(float)
    if (a[..., 3] < 250).any():
        m = a[..., 3] > 128
    else:
        bg = np.median(np.concatenate([a[0, :, :3], a[-1, :, :3], a[:, 0, :3], a[:, -1, :3]]), 0)
        m = np.abs(a[..., :3] - bg).sum(-1) > 30
    return ndimage.binary_erosion(m, iterations=2), a[..., :3]


def slots_of(tpl_rgb, key_file, mask):
    """Each used pixel's material slot, by the nearest key colour in the texture key."""
    key = json.load(open(key_file, encoding='utf-8'))
    slots = key.get('slots', key)
    names, cols = [], []
    for n, s in slots.items():
        c = s.get('key') if isinstance(s, dict) else s
        if isinstance(c, str) and c.startswith('#') and len(c) == 7:
            names.append(n)
            cols.append([int(c[i:i + 2], 16) for i in (1, 3, 5)])
    if not names:
        return None, [], {}
    cols = np.array(cols, float)
    d = ((tpl_rgb[..., None, :] - cols[None, None]) ** 2).sum(-1)
    idx = d.argmin(-1)
    idx[~mask] = -1
    return idx, names, {n: s for n, s in slots.items() if isinstance(s, dict)}


def best_shift(a, b):
    """Where b's edges line up best with a's, within +-SHIFT px (half resolution, every 2 px)."""
    def edges(x):
        x = ndimage.gaussian_filter(x, 1.5)
        e = np.hypot(ndimage.sobel(x, 0), ndimage.sobel(x, 1))
        e = e[::2, ::2]
        return (e - e.mean()) / (e.std() + 1e-9)
    ea, eb = edges(a), edges(b)
    c = SHIFT // 2 + 1
    best = (-9.0, 0, 0)
    for dy in range(-SHIFT // 2, SHIFT // 2 + 1):
        for dx in range(-SHIFT // 2, SHIFT // 2 + 1):
            r = np.roll(np.roll(eb, dy, 0), dx, 1)[c:-c, c:-c]
            v = float((ea[c:-c, c:-c] * r).mean())
            if v > best[0]:
                best = (v, dy * 2, dx * 2)
    return best


def cmd_maps(colour, relief, out, template=None, key=None, depth=0.06, density=100.0):
    col = np.asarray(Image.open(colour).convert('RGB')).astype(float) / 255
    H, W = col.shape[:2]
    rim = Image.open(relief).convert('RGB')
    if rim.size != (W, H):
        rim = rim.resize((W, H), Image.LANCZOS)
    rel = lum(np.asarray(rim).astype(float) / 255)
    mask, tpl = used_mask(template, (H, W))
    fails, notes = [], []

    peak, dy, dx = best_shift(lum(col), rel)
    aligned = abs(dy) <= MATCH_TOL and abs(dx) <= MATCH_TOL
    notes.append('aligned: the edges match best at a shift of (%d, %d) px (match %.2f)' % (dx, dy, peak))
    if peak < 0.15:
        fails.append('the relief\'s edges do not follow the painting\'s at all (match %.2f): ask again' % peak)
    elif not aligned:
        fails.append('the relief is shifted (%d, %d) px from the painting: ask again, never shift it by hand' % (dx, dy))
    r = float(np.corrcoef(rel[mask], lum(col)[mask])[0, 1])
    notes.append('the relief follows the painting\'s brightness %.2f (most %.2f)' % (r, GREY_MAX))
    if r > GREY_MAX:
        fails.append('the relief is the painting in grey (%.2f), not its shape' % r)

    s5, s95 = np.percentile(ndimage.gaussian_filter(rel, 1.0)[mask], [5, 95])   # the picture as it came back, before any cleaning
    gspan = float(s95 - s5)
    notes.append('height span (the middle 90%%): %.2f of black to white (least %.2f)' % (gspan, SPAN_MIN))
    if gspan < SPAN_MIN:
        fails.append('the relief is nearly flat (span %.2f)' % gspan)
    if template:
        side, amt = lamp(rel, mask)
        notes.append('light painted in: the rims facing %s are %.2f brighter than the opposite side (most %.2f)' % (side or '-', amt, LAMP_MAX))
        if amt > LAMP_MAX:
            notes.append('LOOK: the relief has a lamp painted in from %s. It is used as it is: dividing it out smears wood '
                         'into streaks. The lit picture decides.' % side)
    h = ndimage.gaussian_filter(rel, 1.0)
    p5, p95 = np.percentile(h[mask], [5, 95])
    span = max(float(p95 - p5), 1e-6)
    hn = np.clip((h - p5) / max(span, 0.02), 0, 1)
    hn[~mask] = float(np.median(hn[mask]))                # outside the patches: the patches' own middle, so no cliff at a border
    broad = ndimage.gaussian_filter(hn, 24)
    hh = (hn - broad) + 0.35 * (broad - 0.5)              # the fine relief full, the broad tones calm (the method's "neutral broad")
    gx = ndimage.sobel(hh, 1) / 8.0
    gy = ndimage.sobel(hh, 0) / 8.0                        # + down the picture
    k = depth * density                                    # studs of height per pixel step of the 0..1 relief
    n = np.dstack([-gx * k, gy * k, np.ones_like(hh)])     # OpenGL: green = up the picture (v up)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    tilt = np.degrees(np.arccos(np.clip(n[..., 2], -1, 1)))
    mt = float(tilt[mask].mean())
    notes.append('normal tilt: mean %.1f degrees over the used area (2 to 35 reads well)' % mt)
    if not 2 <= mt <= 35:
        notes.append('LOOK: the tilt %.1f is outside 2 to 35: check --depth %g and --density %g, and look at the lit picture'
                     % (mt, depth, density))
    n[~mask] = (0, 0, 1)

    base = np.full((H, W), 0.75)
    metal = np.zeros((H, W))
    per_slot, metal_slots = {}, []
    if tpl is not None and key:
        idx, names, entries = slots_of(tpl, key, mask)
        if idx is not None:
            for k, nm in enumerate(names):
                m = idx == k
                if m.any():
                    base[m] = texkey.rough(entries.get(nm, {}), ROUGH.get(nm, 0.75))
                    metal[m] = texkey.metal(entries.get(nm, {}), METAL.get(nm, 0.0))
                    if metal[m].max() > 0:
                        metal_slots.append(nm)
    rough = np.clip(base + np.clip(-(hn - broad) * 0.6, -0.1, 0.1), 0.04, 1.0)
    if tpl is not None and key and idx is not None:
        for k, nm in enumerate(names):
            m = idx == k
            if m.sum() > 200:
                per_slot[nm] = [round(float(x), 2) for x in np.percentile(rough[m], [5, 50, 95])]
    rough_all = [round(float(x), 2) for x in np.percentile(rough[mask], [5, 50, 95])]
    rough[~mask] = 1.0
    metal[~mask] = 0.0

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    Image.fromarray((hn * 255).astype(np.uint8)).save(out + '-height.png')
    if metal_slots:                                        # written only where there is metal: a black map is a wasted picture
        Image.fromarray((metal * 255).round().astype(np.uint8)).save(out + '-metalness.png')
    Image.fromarray(((n + 1) / 2 * 255).round().astype(np.uint8)).save(out + '-normal.png')
    Image.fromarray((rough * 255).round().astype(np.uint8)).save(out + '-roughness.png')

    def shade(Lx, Ly):
        L = np.array([Lx, Ly, 0.55])
        L /= np.linalg.norm(L)
        return np.clip((n * L).sum(-1), 0, 1)              # n's y is up the picture: a light from above has Ly > 0

    def lit(d):
        return np.clip(col * (0.3 + 0.85 * d)[..., None], 0, 1)
    dl, dr = shade(-0.8, 0.5), shade(0.8, 0.5)
    moved = float((np.abs(dl - dr)[mask] > 0.1).mean())
    notes.append('the highlight moves: %.0f%% of the used area changes light by more than 0.1 between a lamp on the left and one '
                 'on the right (least %.0f%%)' % (moved * 100, MOVE_MIN * 100))
    if moved < MOVE_MIN:
        fails.append('the normal map barely changes with the light (%.0f%% moves): it will read flat' % (moved * 100))
    k = 520 / H
    tiles = [col, lit(dl), lit(dr)]
    sheet = Image.new('RGB', (int(W * k) * 3 + 40, int(H * k)), (255, 255, 255))
    for i, t in enumerate(tiles):
        sheet.paste(Image.fromarray((t * 255).astype(np.uint8)).resize((int(W * k), int(H * k))), (i * (int(W * k) + 20), 0))
    sheet.save(out + '-lit.png')

    rep = {'colour': colour, 'relief': relief, 'depth': depth, 'density': density, 'shift': [dx, dy], 'match': round(peak, 3),
           'grey_corr': round(r, 3), 'span': round(gspan, 3), 'tilt_mean': round(mt, 2), 'highlight_moves': round(moved, 3),
           'roughness_by_slot': per_slot, 'roughness_used_area': rough_all, 'metal_slots': metal_slots,
           'metal_share': round(float((metal[mask] > 0).mean()), 3),
           'result': 'FAIL' if fails else 'PASS', 'fails': fails}
    json.dump(rep, open(out + '-maps.json', 'w', encoding='utf-8'), indent=1)
    for s in notes:
        print('  ' + s)
    for nm, p in per_slot.items():
        print('  roughness %-10s p5 %.2f  p50 %.2f  p95 %.2f' % (nm, *p))
    print('  roughness on the used area: p5 %.2f  p50 %.2f  p95 %.2f' % tuple(rough_all))
    print('  metal: %s' % ('%.0f%% of the used area (%s) -> %s-metalness.png' % ((metal[mask] > 0).mean() * 100, ', '.join(metal_slots), out)
                             if metal_slots else 'none on this sheet (no metal map written)'))
    print('wrote %s-height.png, -normal.png (OpenGL), -roughness.png, -lit.png, -maps.json' % out)
    print('which maps ship is your project\'s budget: each one is another picture in a phone\'s memory. Measure '
          'what they do on the model with paint_look.py --sweep before shipping any.')
    if fails:
        print('relief_maps: FAIL (%s)' % '; '.join(fails))
        sys.exit(1)
    print('relief_maps: PASS (now READ %s-lit.png: the highlight must move between the two lit copies)' % out)


def main(a):
    sys.stdout.reconfigure(encoding='utf-8')
    if len(a) >= 4 and a[0] == 'prompt':
        return cmd_prompt(a[1], a[2], a[3])
    if len(a) >= 4 and a[0] == 'maps':
        opt = {}
        rest = a[4:]
        for i in range(0, len(rest) - 1, 2):
            opt[rest[i].lstrip('-')] = rest[i + 1]
        return cmd_maps(a[1], a[2], a[3], opt.get('template'), opt.get('key'), float(opt.get('depth', 0.06)),
                        float(opt.get('density', 100)))
    print(__doc__)
    sys.exit(2)


if __name__ == '__main__':
    main(sys.argv[1:])
