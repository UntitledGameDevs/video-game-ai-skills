"""Do a sheet's views agree? One fixed measure for every drawn sheet (concept-views, steps 2, 3 and 4).

The views are separate pictures on the locked orthographic cameras (sheet_cameras.py): Blender +Z up, the subject
facing -Y, its left +X. Front 0 (image right = +X), left three-quarter 45 (image right = (X+Y)/sqrt2), left profile
90 (image right = +Y, the front points left), back 180 (image right = -X), top (image right = +X, the front at the
bottom). The image tool does not keep one scale between pictures, so every view is measured in its own height (the
top in its own width) and every check is free of scale.

Checks (the pass line is in PASS below):
  mirror  front against the back seen flipped: the same outline in an orthographic pair (the share of each outline
          within the wobble of the other, the smaller of the two)
  hull    carve one 3D shape from all the outlines, project it back into each view: how much of each view the others
          can explain (a gap in one view that another shows solid makes the solid view score low)
  sizes   width front = width back, depth side = depth top, width/depth front:top (within 5%)

Usage: python sheet_agreement.py <out.json> front=<png> [quarter=<png>] [side=<png>] [back=<png>] [top=<png>]
       [--bg R,G,B] [--diff 60]
(The skill passes front, side, back and top. A three-quarter view is a reference for the eye; the tool still takes
one for a looser check, but the skill does not score it.)

Heights at the shared scale (concept-views, step 4, after each view is registered to the head): the checks above are free of scale,
so a view drawn too short or too tall at its true scale still passes them (in an earlier run a hair's three-quarter
crown sat 0.17 stud lower than in the other three views). Turning about the vertical axis cannot change a height, so every
elevation's top and bottom, in studs from the registered head centre, must agree within 5% of the piece's height:
  python sheet_agreement.py --heights front=<png>@<centre y px>,<px per stud> quarter=... side=... back=...
       [--bg R,G,B] [--diff 60]
(the top view is not an elevation and is left out). A view outside it is drawn again (from the picture reserve).
Prints one line per check and PASS or FAIL; writes the numbers and a picture of each view's unexplained part
(<out>.png: the view's outline grey, the part the other views cannot explain red).
"""
import json, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import binary_fill_holes, binary_dilation

PASS = dict(mirror=0.90, hull=0.90, sizes=0.05)
TOL = 0.015      # the image tool's wobble: each outline may sit this far off (share of the view's height)
N = 200          # voxels along the longest side; voxels are cubes, and a view is compared at one bin per voxel
R = None         # bins per unit, set from the voxel size in run()

def mask(path, bg=None, diff=60):
    im = np.asarray(Image.open(path).convert('RGB')).astype(int)
    if bg is None:
        edge = np.concatenate([im[:4].reshape(-1, 3), im[-4:].reshape(-1, 3), im[:, :4].reshape(-1, 3), im[:, -4:].reshape(-1, 3)])
        bg = np.median(edge, axis=0)
    m = np.abs(im - np.asarray(bg)).sum(2) > diff
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))) > 127
    # an outline, not a cut-out: a solid piece drawn alone never shows the background through itself, so holes are
    # filled (a gap seen through a garment's front shows its own back panel, not the backdrop)
    m = binary_fill_holes(m)
    ys, xs = np.nonzero(m)
    if len(xs) == 0:
        raise SystemExit(f'no subject found in {path}')
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

class View:
    """A cropped outline in units of its own height (or, for the top, its own width), centred on its box."""
    def __init__(self, m, by='height'):
        self.m = m
        h, w = m.shape
        self.md = binary_dilation(m, iterations=max(1, round(TOL * h)))   # the outline with the wobble allowed
        self.unit = h if by == 'height' else w
        self.w, self.h = w / self.unit, h / self.unit       # extents in units
    def inside(self, u, v, loose=False):
        """u across (image right +), v up (image up +), both centred on the box, in units."""
        h, w = self.m.shape
        col = np.floor((u + self.w / 2) * self.unit).astype(int)
        row = np.floor((self.h / 2 - v) * self.unit).astype(int)
        ok = (col >= 0) & (col < w) & (row >= 0) & (row < h)
        out = np.zeros(u.shape, bool)
        out[ok] = (self.md if loose else self.m)[row[ok], col[ok]]
        return out
    def binned(self):
        """The outline at R bins per unit, on a grid centred on the box."""
        bw, bh = int(np.ceil(self.w * R)) + 2, int(np.ceil(self.h * R)) + 2
        uu = (np.arange(bw) + .5) / R - bw / R / 2
        vv = bh / R / 2 - (np.arange(bh) + .5) / R
        U, V = np.meshgrid(uu, vv)
        return self.inside(U, V), (bw, bh)

def iou(a, b):
    return float((a & b).sum() / max((a | b).sum(), 1))

def run(views, out):
    F = views['front']
    res, ok = {}, True
    # the subject's box, in front-height units: x from the front, y (depth) from the side or top, z 0..1
    X = F.w / 2
    Yd = None
    if 'side' in views: Yd = views['side'].w * (F.h / views['side'].h) / 2
    elif 'top' in views: Yd = views['top'].h * F.w / 2
    else: Yd = X
    global R
    vox = 2 * max(X, Yd, .5) / N
    R = 1 / vox
    # sizes, free of scale
    sizes = {}
    if 'back' in views:
        sizes['width front:back'] = views['back'].w / views['back'].h / (F.w / F.h)
    if 'side' in views and 'top' in views:
        side_depth_over_height = views['side'].w / views['side'].h
        top_depth_over_width = views['top'].h            # top measured in its own width = front width
        sizes['depth side:top'] = (top_depth_over_width * F.w / F.h) / side_depth_over_height
    res['sizes'] = {k: round(v, 4) for k, v in sizes.items()}
    worst = max([abs(v - 1) for v in sizes.values()] or [0])
    res['sizes_pass'] = worst <= PASS['sizes']
    ok &= res['sizes_pass']
    # mirror: front against the back flipped
    if 'back' in views:
        a, (bw, bh) = F.binned()
        B = views['back']
        uu = (np.arange(bw) + .5) / R - bw / R / 2
        vv = bh / R / 2 - (np.arange(bh) + .5) / R
        U, Vv = np.meshgrid(uu, vv)
        # the back in the front's units: same height, flipped across
        b = B.inside(-U, Vv)          # both views are one unit tall
        al, bl = F.inside(U, Vv, True), B.inside(-U, Vv, True)
        # how much of each lies within the wobble of the other
        res['mirror'] = round(float(min((a & bl).sum() / max(a.sum(), 1), (b & al).sum() / max(b.sum(), 1))), 4)
        ok &= res['mirror'] >= PASS['mirror']
    # hull: carve voxels by every outline
    xs = np.arange(-X, X + vox / 2, vox, dtype=np.float32); ys = np.arange(-Yd, Yd + vox / 2, vox, dtype=np.float32)
    zs = np.arange(-.5, .5 + vox / 2, vox, dtype=np.float32)
    Xg, Yg, Zg = np.meshgrid(xs, ys, zs, indexing='ij')
    keep = np.ones(Xg.shape, bool)
    proj = {}
    for name, V in views.items():
        s = 1 / F.h * V.h if name != 'top' else None
        if name == 'front':  u, v, k = Xg, Zg, 1
        elif name == 'back': u, v, k = -Xg, Zg, 1
        elif name == 'side': u, v, k = Yg, Zg, 1
        elif name == 'quarter': u, v, k = (Xg + Yg) / np.sqrt(2), Zg, 1
        elif name == 'top':  u, v, k = Xg, Yg, 1
        if name == 'top':
            # the top is in its own width; the front's width in front-height units is F.w
            proj[name] = (u / F.w, v / F.w)
        else:
            # every other view is in its own height; front height = 1 unit here
            proj[name] = (u, v)
        keep &= V.inside(*proj[name], True)
    res['hull_voxels'] = int(keep.sum())
    hull = {}
    pics = []
    for name, V in views.items():
        a, (bw, bh) = V.binned()
        u, v = proj[name]
        u, v = u[keep], v[keep]
        col = np.floor((u + bw / R / 2) * R).astype(int); row = np.floor((bh / R / 2 - v) * R).astype(int)
        p = np.zeros((bh, bw), bool)
        good = (col >= 0) & (col < bw) & (row >= 0) & (row < bh)
        p[row[good], col[good]] = True
        p = np.asarray(Image.fromarray((p * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 127
        p &= a
        hull[name] = round(float(p.sum() / max(a.sum(), 1)), 4)
        pic = np.full((bh, bw, 3), 40, np.uint8); pic[a] = (150, 150, 150); pic[a & ~p] = (230, 40, 40)
        pics.append(Image.fromarray(pic).resize((int(bw * 300 / bh), 300)))
    res['hull'] = hull
    res['hull_pass'] = min(hull.values()) >= PASS['hull']
    ok &= res['hull_pass']
    res['pass_line'] = PASS
    res['result'] = 'PASS' if ok else 'FAIL'
    json.dump(res, open(out, 'w'), indent=1)
    sheet = Image.new('RGB', (sum(p.width for p in pics) + 10 * len(pics), 300), (20, 20, 20)); x = 0
    for p in pics: sheet.paste(p, (x, 0)); x += p.width + 10
    sheet.save(out.rsplit('.', 1)[0] + '.png')
    for k in ('sizes', 'mirror', 'hull'):
        if k in res: print(k, res[k])
    print(res['result'])
    return res

def heights(views, bg=None, diff=60):
    """views: {name: (png, centre_y_px, px_per_stud)}. Top and bottom of each elevation in studs above the centre."""
    rows = {}
    for k, (path, cy, ppu) in views.items():
        ys = np.nonzero(mask(path, bg, diff).any(1))[0]
        rows[k] = dict(top=round((cy - ys.min()) / ppu, 3), bottom=round((cy - ys.max()) / ppu, 3))
    tops = [r['top'] for r in rows.values()]; bots = [r['bottom'] for r in rows.values()]
    height = float(np.median(tops) - np.median(bots))
    spread = max(max(tops) - min(tops), max(bots) - min(bots)) / height
    worst = max(rows, key=lambda k: max(abs(rows[k]['top'] - np.median(tops)), abs(rows[k]['bottom'] - np.median(bots))))
    for k, r in rows.items(): print(f"{k:8s} top {r['top']:+.3f}  bottom {r['bottom']:+.3f} studs")
    ok = spread <= PASS['sizes']
    print(f"heights spread {spread:.3f} of the height (at most {PASS['sizes']}); furthest off: {worst}")
    print('PASS' if ok else 'FAIL')
    return dict(views=rows, spread=round(spread, 4), worst=worst, result='PASS' if ok else 'FAIL')

if __name__ == '__main__':
    args = sys.argv[1:]
    if not args or args[0] in ('-h', '--help'):
        sys.exit(__doc__)
    if args and args[0] == '--heights':
        args.pop(0); bg = None; diff = 60; vs = {}
        while args:
            a = args.pop(0)
            if a == '--bg': bg = [int(c) for c in args.pop(0).split(',')]
            elif a == '--diff': diff = int(args.pop(0))
            else:
                k, rest = a.split('=', 1); path, nums = rest.rsplit('@', 1); cy, ppu = nums.split(',')
                vs[k] = (path, float(cy), float(ppu))
        r = heights(vs, bg, diff); sys.exit(0 if r['result'] == 'PASS' else 1)
    out = args.pop(0); bg = None; diff = 60; paths = {}
    while args:
        a = args.pop(0)
        if a == '--bg': bg = [int(c) for c in args.pop(0).split(',')]
        elif a == '--diff': diff = int(args.pop(0))
        else:
            k, p = a.split('=', 1); paths[k] = p
    views = {k: View(mask(p, bg, diff), 'width' if k == 'top' else 'height') for k, p in paths.items()}
    sys.exit(0 if run(views, out)['result'] == 'PASS' else 1)
