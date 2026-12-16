"""Measure a limb's body style from its outline (character-from-drawings, references/body-styles.md).

Works on any picture of limb blocks on a plain background: a drawn sheet view, or a render of a built part on the
locked cameras. Each block is measured in its own width, so no scale is needed:
  fill   the outline's area over its bounding box's area (a perfect Roblox box is 1.00; rounder and more muscular is less)
  round  the mean corner radius over the block's width: each corner's square is set by its own end and the side
         edge right next to that end, so pads bulging further along a side do not count as soft corners (an older
         measure used the bounding box, so a padded side view read high from its muscles, and one run flattened a
         good drawing chasing that number). round_box keeps the old number for comparison.
  wave   how far each side edge (left, right) waves off a straight line between the corners, over the width: the
         muscle pads pushing the silhouette (0 for a straight-sided box). Measure it on an edge that stands clear
         against the background (the concept's arm: its outer edge), and compare a drawing's same edge with it.
  swell  how far the widest row reaches past the narrower of the block's two ends (read just inside its rounded
         corners), over the width (0 for a straight box)

Usage: python body_style.py <png> [--split N] [--diff 60] [--color R,G,B --tol 60] [--contact SPEC[,SPEC]]
  --contact  only the area where this block connects to another (contact_edges.py names it per view) must stay
             straight, wave at most 0.015, or the view fails: 'ends' (the joint ends, top and bottom), 'left' or
             'right' (a whole side), or 'left:0-0.35' (that side over a span of the height, 0 = top: the upper
             arm's shoulder and underarm). The rest of every edge is free to carry the pads.
  --split N  the picture shows N blocks stacked top to bottom (an arm: upper arm, forearm, hand); they are cut apart
             at the N-1 narrowest rows between them.
Prints one line per block and the mean, and writes <png>.style.json.
"""
import json, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import binary_fill_holes, label

CORNER_MAX = 0.12  # the largest corner the Carved block row allows, over the width
CONTACT_FLAT = 0.015  # set on one arm: its flat contact edges read 0.000; a wrongly padded contact edge read 0.043

def mask(path, diff=60, color=None, tol=60):
    im = np.asarray(Image.open(path).convert('RGB')).astype(int)
    if color is not None:
        # the part by its own colour (the brief's hex for it), for a part seen against clothes rather than background
        m = np.abs(im - np.array(color)).sum(2) < tol
        m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(7))) > 127
        lab, k = label(m)
        if k:
            m = lab == (np.argmax(np.bincount(lab.ravel())[1:]) + 1)
        return binary_fill_holes(m)
    edge = np.concatenate([im[:4].reshape(-1, 3), im[-4:].reshape(-1, 3), im[:, :4].reshape(-1, 3), im[:, -4:].reshape(-1, 3)])
    m = np.abs(im - np.median(edge, axis=0)).sum(2) > diff
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))) > 127
    return binary_fill_holes(m)

def crop(b):
    ys, xs = np.nonzero(b)
    return b[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

def edge_wave(b, side, lo=0.15, hi=0.85):
    """How far one edge waves off a straight line, over the block width. left/right: rows lo..hi of the height
    (0 = top); top/bottom (the joint ends): columns 15-85% of the width."""
    b = crop(b); h, w = b.shape
    # skip only the small rounded corner the style allows (at most 0.12 of the width): a shoulder that pinches in
    # under the top and bulges out again must count as a wave, not as a big round corner
    rc = int(np.ceil(CORNER_MAX * w))
    if side in ('left', 'right'):
        a, z = max(int(lo * h), rc), min(max(int(hi * h), int(lo * h) + 4), h - rc)
        pts = [(y, (np.nonzero(b[y])[0].min() if side == 'left' else np.nonzero(b[y])[0].max())) for y in range(a, min(z, h)) if b[y].any()]
    else:
        a, z = max(int(0.15 * w), rc), min(int(0.85 * w), w - rc)
        pts = [(x, (np.nonzero(b[:, x])[0].min() if side == 'top' else np.nonzero(b[:, x])[0].max())) for x in range(a, z) if b[:, x].any()]
    if len(pts) < 4:
        return 0.0
    t, v = np.array(pts).T
    k = np.polyfit(t, v, 1); res = v - np.polyval(k, t)
    return round(float((res.max() - res.min()) / w), 3)

def contact_check(b, spec):
    """spec: 'left', 'right', 'left:0-0.35' (only that span of the height, 0 = top), or 'ends' (top and bottom)."""
    if spec == 'ends':
        return max(edge_wave(b, 'top'), edge_wave(b, 'bottom'))
    side, _, span = spec.partition(':')
    lo, hi = (float(v) for v in span.split('-')) if span else (0.15, 0.85)
    return edge_wave(b, side, lo, hi)

def corner_radius(b, k):
    """Mean radius of the four real corners: each corner's square is set by its own end and the side edge just
    next to that end (the median edge 0.35 to 0.6 of the width in from the end), so a pad bulging out further along
    the side, which empties the bounding box's corner, is not counted as a soft corner."""
    h, w = b.shape
    lo, hi = int(0.35 * w), max(int(0.6 * w), int(0.35 * w) + 2)
    hi = min(hi, h // 2)
    lo = min(lo, hi - 1)
    radii = []
    for top in (True, False):
        rows = range(lo, hi) if top else range(h - hi, h - lo)
        cols = np.nonzero(b[0] if top else b[-1])[0]
        for left in (True, False):
            xs = [(np.nonzero(b[y])[0].min() if left else np.nonzero(b[y])[0].max()) for y in rows if b[y].any()]
            if not xs:
                continue
            x = int(np.median(xs))
            ys = range(0, k) if top else range(h - k, h)
            xr = range(x, min(x + k, w)) if left else range(max(x - k + 1, 0), x + 1)
            sq = b[np.ix_(list(ys), list(xr))]
            radii.append(np.sqrt((~sq).sum() / (1 - np.pi / 4)))
    return float(np.mean(radii)) if radii else 0.0

def measure(b):
    ys, xs = np.nonzero(b)
    b = b[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = b.shape
    fill = b.sum() / (h * w)
    k = max(2, int(0.35 * min(h, w)))
    corners = [b[:k, :k], b[:k, -k:], b[-k:, :k], b[-k:, -k:]]
    empty = np.mean([(~c).sum() for c in corners])
    r_box = np.sqrt(empty / (1 - np.pi / 4))
    r = corner_radius(b, k)
    widths = b.sum(1)
    # the ends are read just inside the rounded corners (15-25% and 75-85% of the height), so corner rounding is not
    # counted as swell
    q = lambda f: int(f * h)
    ends = min(np.median(widths[q(0.15):max(q(0.25), q(0.15) + 1)]), np.median(widths[q(0.75):max(q(0.85), q(0.75) + 1)]))
    core = widths[q(0.15):max(q(0.85), q(0.15) + 1)]
    # how much each side edge waves off a straight line (muscle pads pushing the silhouette), over the width
    rows = range(q(0.15), max(q(0.85), q(0.15) + 2))
    wave = {}
    for side in ('left', 'right'):
        xs, ys = [], []
        for y in rows:
            hit = np.nonzero(b[y])[0]
            if len(hit):
                xs.append(hit.min() if side == 'left' else hit.max()); ys.append(y)
        if len(xs) > 3:
            k = np.polyfit(ys, xs, 1); res = np.array(xs) - np.polyval(k, ys)
            wave[side] = round(float((res.max() - res.min()) / w), 3)
        else:
            wave[side] = 0.0
    return dict(wave_left=wave['left'], wave_right=wave['right'], fill=round(float(fill), 3), round=round(float(r / w), 3), round_box=round(float(r_box / w), 3), swell=round(float((core.max() - ends) / w), 3), w=w, h=h)

def blocks(m, n):
    lab, k = label(m)
    if k == 0:
        raise SystemExit('nothing found')
    sizes = [(lab == i).sum() for i in range(1, k + 1)]
    out = []
    for i in np.argsort(sizes)[::-1]:
        if sizes[i] < 0.02 * m.sum():
            continue
        out.append(lab == i + 1)
    out.sort(key=lambda b: np.nonzero(b)[1].min())
    if n <= 1:
        return out
    split = []
    for b in out:
        ys = np.nonzero(b)[0]
        y0, y1 = ys.min(), ys.max()
        widths = b[y0:y1 + 1].sum(1).astype(float)
        cuts = []
        lo = int(0.15 * len(widths))
        cand = np.argsort(widths[lo:-lo])[:]
        for c in cand:
            c = int(c) + lo
            if all(abs(c - d) > 0.15 * len(widths) for d in cuts):
                cuts.append(c)
            if len(cuts) == n - 1:
                break
        edges = [0] + sorted(cuts) + [len(widths)]
        for a, z in zip(edges[:-1], edges[1:]):
            part = np.zeros_like(b)
            part[y0 + a:y0 + z] = b[y0 + a:y0 + z]
            if part.sum():
                split.append(part)
    return split

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'):
        sys.exit(__doc__)
    path = a.pop(0); n = 1; diff = 60; color = None; tol = 60; contact = None
    while a:
        f = a.pop(0)
        if f == '--split': n = int(a.pop(0))
        elif f == '--diff': diff = int(a.pop(0))
        elif f == '--color': color = [int(v) for v in a.pop(0).split(',')]
        elif f == '--tol': tol = int(a.pop(0))
        elif f == '--contact': contact = a.pop(0)
    res = [measure(b) for b in blocks(mask(path, diff, color, tol), n)]
    for i, r in enumerate(res):
        print(f'block {i + 1}: fill {r["fill"]:.3f}  round {r["round"]:.3f}  swell {r["swell"]:.3f}  wave left {r["wave_left"]:.3f} right {r["wave_right"]:.3f}')
    mean = {k: round(float(np.mean([r[k] for r in res])), 3) for k in ('fill', 'round', 'swell', 'wave_left', 'wave_right')}
    print('mean:', mean)
    flat = None
    if contact:
        bl = blocks(mask(path, diff, color, tol), n)
        flat = True
        for spec in contact.split(','):
            worst = max(contact_check(b, spec) for b in bl)
            ok = worst <= CONTACT_FLAT; flat = flat and ok
            print(f'contact ({spec}): wave {worst:.3f}, at most {CONTACT_FLAT}: {"PASS" if ok else "FAIL"}')
    json.dump(dict(blocks=res, mean=mean, contact=contact, contact_flat=flat), open(path + '.style.json', 'w'), indent=1)
    sys.exit(1 if flat is False else 0)
