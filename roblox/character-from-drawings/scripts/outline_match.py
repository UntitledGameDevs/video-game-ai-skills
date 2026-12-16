"""The one scorer: how well a model's outline matches a drawing's, view by view (character-from-drawings, steps 9, 9b
and 11). Every version and every builder is scored this one way, so numbers can be compared.

Each view is a pair: the reference (a concept view or a part sheet view) and a render of the model on the same locked
camera, each on a plain background. Each picture is masked (it differs from its own border colour), holes filled.

Two ways to lay them on each other:
  box     (default) each outline is cropped to its own box and scaled to the same height, centred, feet level.
          Right for a whole character or one part against its own sheet.
  place   give every picture as <png>@<cy>,<ppu>,<cx>: the row and column of a fixed point (the head centre) and
          pixels per stud, from step 8's registration. Both are laid out in studs, so size and place both count.
          Use it for a piece on the body (a hat, a vest), and feed the overlay to place_check.py.

Usage:
  python outline_match.py <overlay.png> <view>=<reference.png>[@cy,ppu,cx] <render.png>[@cy,ppu,cx] [<view>=... ...]
         [--ref-color R,G,B] [--model-color R,G,B] [--tol 70] [--diff 60] [--bar 0.75] [--hint quarter]
  --ref-color / --model-color  keep only pixels near that colour (summed over R, G, B, within --tol): one piece cut
                               out of a whole view by its sampled hex. Without it the whole subject counts.
  --bar    every scored view must reach this overlap (intersection over union) for PASS; leave it out to only print
  --hint   a view printed but never counted (default: quarter; the skill scores four sides only)
Writes <overlay.png>: one equal-width tile per view, the reference's pixels red, the model's blue, both dark; and
<overlay>.json with the numbers. Exit 0 PASS (or no bar), 1 FAIL, 2 bad input.

  python outline_match.py --self-test     makes two small pictures in a temp folder and checks itself
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import binary_fill_holes

RED, BLUE, DARK, PAPER = (240, 80, 60), (50, 130, 240), (35, 40, 60), (225, 228, 232)
TILE_H = 400


class BadInput(Exception):
    pass


def split_place(spec):
    """'<png>@cy,ppu,cx' -> (png, (cy, ppu, cx)) or (png, None)."""
    if '@' in spec:
        path, nums = spec.rsplit('@', 1)
        try:
            v = [float(x) for x in nums.split(',')]
        except ValueError:
            return spec, None
        if len(v) != 3 or v[1] <= 0:
            raise BadInput(f"'{spec}': the place must be @<cy>,<ppu>,<cx> with ppu above 0")
        return path, tuple(v)
    return spec, None


def mask(path, color=None, tol=70, diff=60):
    if not os.path.isfile(path):
        raise BadInput(f'no such picture: {path}')
    im = np.asarray(Image.open(path).convert('RGB')).astype(int)
    if color is not None:
        m = np.abs(im - np.array(color)).sum(2) < tol
    else:
        edge = np.concatenate([im[:4].reshape(-1, 3), im[-4:].reshape(-1, 3), im[:, :4].reshape(-1, 3), im[:, -4:].reshape(-1, 3)])
        m = np.abs(im - np.median(edge, axis=0)).sum(2) > diff
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))) > 127
    m = binary_fill_holes(m)
    if not m.any():
        raise BadInput(f'nothing found in {path}')
    return m


def resize(m, w, h):
    return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((max(1, w), max(1, h)), Image.NEAREST)) > 127


def lay_box(a, b):
    """Each cropped to its box, scaled to TILE_H tall, centred, bottoms level."""
    out = []
    for m in (a, b):
        ys, xs = np.nonzero(m)
        c = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        out.append(resize(c, round(c.shape[1] * TILE_H / c.shape[0]), TILE_H))
    w = max(o.shape[1] for o in out) + 20
    tiles = []
    for o in out:
        t = np.zeros((TILE_H + 20, w), bool)
        x0 = (w - o.shape[1]) // 2
        t[10:10 + TILE_H, x0:x0 + o.shape[1]] = o
        tiles.append(t)
    return tiles


def lay_place(a, pa, b, pb):
    """Both in studs around the fixed point, sampled at one shared scale."""
    boxes = []
    for m, (cy, ppu, cx) in ((a, pa), (b, pb)):
        ys, xs = np.nonzero(m)
        boxes.append(((xs.min() - cx) / ppu, (xs.max() + 1 - cx) / ppu, (cy - ys.max() - 1) / ppu, (cy - ys.min()) / ppu))
    u0, u1 = min(bx[0] for bx in boxes), max(bx[1] for bx in boxes)
    v0, v1 = min(bx[2] for bx in boxes), max(bx[3] for bx in boxes)
    pad = 0.05 * (v1 - v0)
    u0, u1, v0, v1 = u0 - pad, u1 + pad, v0 - pad, v1 + pad
    s = TILE_H / (v1 - v0)                                  # output pixels per stud
    W, H = max(8, round((u1 - u0) * s)), TILE_H
    uu = u0 + (np.arange(W) + .5) / s
    vv = v1 - (np.arange(H) + .5) / s
    U, V = np.meshgrid(uu, vv)
    tiles = []
    for m, (cy, ppu, cx) in ((a, pa), (b, pb)):
        col = np.floor(cx + U * ppu).astype(int); row = np.floor(cy - V * ppu).astype(int)
        ok = (col >= 0) & (col < m.shape[1]) & (row >= 0) & (row < m.shape[0])
        t = np.zeros((H, W), bool); t[ok] = m[row[ok], col[ok]]
        tiles.append(t)
    return tiles


def run(argv):
    if not argv:
        raise BadInput('nothing given')
    out = argv.pop(0)
    opt = dict(ref=None, model=None, tol=70, diff=60, bar=None, hint={'quarter'})
    pairs, i = [], 0
    while i < len(argv):
        a = argv[i]
        if a in ('--ref-color', '--model-color'):
            opt['ref' if a == '--ref-color' else 'model'] = [int(v) for v in argv[i + 1].split(',')]; i += 2
        elif a in ('--tol', '--diff'):
            opt[a[2:]] = int(argv[i + 1]); i += 2
        elif a == '--bar':
            opt['bar'] = float(argv[i + 1]); i += 2
        elif a == '--hint':
            opt['hint'] = set(argv[i + 1].split(',')); i += 2
        elif '=' in a and not a.startswith('--'):
            if i + 1 >= len(argv):
                raise BadInput(f"'{a}' has no render after it")
            view, ref = a.split('=', 1)
            pairs.append((view, ref, argv[i + 1])); i += 2
        else:
            raise BadInput(f"don't understand '{a}'")
    if not pairs:
        raise BadInput('no views given')
    rows, tiles, ok = {}, [], True
    for view, ref, ren in pairs:
        rp, rplace = split_place(ref)
        mp, mplace = split_place(ren)
        if (rplace is None) != (mplace is None):
            raise BadInput(f'{view}: give a place for both pictures or for neither')
        a = mask(rp, opt['ref'], opt['tol'], opt['diff'])
        b = mask(mp, opt['model'], opt['tol'], opt['diff'])
        ta, tb = lay_place(a, rplace, b, mplace) if rplace else lay_box(a, b)
        iou = float((ta & tb).sum() / max(1, (ta | tb).sum()))
        hint = view in opt['hint']
        good = opt['bar'] is None or iou >= opt['bar']
        if not hint:
            ok &= good
        rows[view] = dict(overlap=round(iou, 4), mode='place' if rplace else 'box', hint=hint,
                          verdict=None if opt['bar'] is None else ('pass' if good else 'FAIL'), reference=rp, render=mp)
        tag = 'hint' if hint else ('' if opt['bar'] is None else ('pass' if good else 'FAIL'))
        print(f'{view:8s} overlap {iou:.3f}  {tag}')
        tiles.append((view, ta, tb))
    # equal-width tiles, so place_check.py can split the overlay by width
    tw = max(t[1].shape[1] for t in tiles); th = max(t[1].shape[0] for t in tiles) + 30
    sheet = Image.new('RGB', (tw * len(tiles), th), PAPER)
    draw = ImageDraw.Draw(sheet)
    for k, (view, ta, tb) in enumerate(tiles):
        pic = np.zeros(ta.shape + (3,), np.uint8); pic[:] = PAPER
        pic[ta & ~tb] = RED; pic[tb & ~ta] = BLUE; pic[ta & tb] = DARK
        x = k * tw + (tw - ta.shape[1]) // 2
        sheet.paste(Image.fromarray(pic), (x, 30))
        draw.text((k * tw + 8, 8), view, fill=(90, 90, 90))
    sheet.save(out)
    verdict = 'PRINTED' if opt['bar'] is None else ('PASS' if ok else 'FAIL')
    json.dump(dict(views=rows, bar=opt['bar'], verdict=verdict, colours=dict(reference=RED, model=BLUE, both=DARK)),
              open(out.rsplit('.', 1)[0] + '.json', 'w'), indent=1)
    print(verdict)
    return ok


def self_test():
    import tempfile
    d = tempfile.mkdtemp(prefix='outline_match_')
    yy, xx = np.mgrid[0:300, 0:200]
    def pic(name, x0, x1, y0, y1, bg=(120, 140, 170), fg=(230, 200, 150), extra=None):
        a = np.zeros((300, 200, 3), np.uint8); a[:] = bg
        a[(xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)] = fg
        if extra:
            ex0, ex1, ey0, ey1, c = extra
            a[(xx >= ex0) & (xx < ex1) & (yy >= ey0) & (yy < ey1)] = c
        Image.fromarray(a).save(os.path.join(d, name)); return os.path.join(d, name)
    ref = pic('ref.png', 60, 140, 40, 260, extra=(60, 140, 30, 60, (200, 40, 40)))      # a body with a red hat
    same = pic('same.png', 70, 150, 50, 270, bg=(60, 60, 60), extra=(70, 150, 40, 70, (200, 40, 40)))
    thin = pic('thin.png', 90, 110, 40, 260)
    small_hat = pic('hat.png', 60, 140, 40, 260, extra=(80, 120, 50, 60, (200, 40, 40)))
    checks = []
    checks.append(('same shape, moved and on another background, passes', run([os.path.join(d, 'o1.png'), f'front={ref}', same, '--bar', '0.9']), True))
    checks.append(('a thin model fails', run([os.path.join(d, 'o2.png'), f'front={ref}', thin, '--bar', '0.75']), False))
    hat = [os.path.join(d, 'o3.png'), f'front={ref}@150,100,100', f'{small_hat}@150,100,100', '--ref-color', '200,40,40',
           '--model-color', '200,40,40', '--bar', '0.75']
    checks.append(('a hat a third of the size fails in place mode', run(hat), False))
    checks.append(('a three-quarter view is only a hint', run([os.path.join(d, 'o4.png'), f'quarter={ref}', thin, '--bar', '0.9']), True))
    try:
        run([os.path.join(d, 'o5.png'), f'front={ref}@1,1,1', thin]); checks.append(('half a place is refused', False, True))
    except BadInput:
        checks.append(('half a place is refused', True, True))
    print('\nself-test:')
    good = True
    for name, got, want in checks:
        good &= got == want
        print(f"  {'ok ' if got == want else 'BAD'} {name}")
    print('SELF-TEST', 'PASS' if good else 'FAIL', '(pictures in ' + d + ')')
    return good


if __name__ == '__main__':
    args = sys.argv[1:]
    if not args or args[0] in ('-h', '--help'):
        print(__doc__); sys.exit(2)
    if args[0] == '--self-test':
        sys.exit(0 if self_test() else 1)
    try:
        sys.exit(0 if run(args) else 1)
    except BadInput as e:
        print('BAD INPUT:', e); sys.exit(2)
