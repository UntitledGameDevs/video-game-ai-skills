"""Is each attached piece the concept's size, in the concept's place? (character-from-drawings, steps 4 and 11)

Reads a piece overlay made by outline_match.py (step 11): one picture per piece, the views side by side in equal-width
tiles at one shared scale, the concept's pixels red, the model's blue, both dark. Splits it into views, and per view compares
the piece's box on the concept with its box on the model:
  size   the model box's width and height over the concept's (1.00 is the same size)
  shift  how far the model box's centre is from the concept's, over the concept box's larger side
With --whole <Whole overlay>, every box is first measured as a share of the whole character's box in that view, so
a piece is judged against the character's body, not against the head scale (the concept's proportions differ from Roblox's).
Bars: size 0.80 to 1.25 both ways, shift at most 0.25, in every view where the concept shows the piece (at least
0.2% of the view). A view where the concept shows the piece and the model shows none fails. A thin or
partly hidden piece (tails, cords) can fail from hiding alone: look at its overlay before fixing.

Usage: python place_check.py <overlay.png> [--whole <Whole.png>] [--views 4] [--names front,side,back,right]
Prints a line per view and PASS or FAIL; writes <overlay>.place.json.
"""
import json, sys
import numpy as np
from PIL import Image

RED, BLUE, DARK = (np.array(c) for c in ((240, 80, 60), (50, 130, 240), (35, 40, 60)))
BAR = dict(size=(0.80, 1.25), shift=0.25, seen=0.002)

def near(im, c, tol=70):
    return np.abs(im - c).sum(2) < tol

def box(m):
    ys, xs = np.nonzero(m)
    if len(xs) == 0:
        return None
    return xs.min(), xs.max() + 1, ys.min(), ys.max() + 1

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'):
        sys.exit(__doc__)
    path = a.pop(0); n = 4; names = ['front', 'side', 'back', 'right']; whole = None
    while a:
        f = a.pop(0)
        if f == '--views': n = int(a.pop(0))
        elif f == '--names': names = a.pop(0).split(',')
        elif f == '--whole': whole = a.pop(0)
    im = np.asarray(Image.open(path).convert('RGB')).astype(int)
    red, blue, dark = near(im, RED), near(im, BLUE), near(im, DARK)
    concept, model = red | dark, blue | dark
    w = im.shape[1] // n
    if whole:
        wi = np.asarray(Image.open(whole).convert('RGB')).astype(int)
        wc, wm = near(wi, RED) | near(wi, DARK), near(wi, BLUE) | near(wi, DARK)
    def rel(b, ref):
        if ref is None:
            return np.array(b, float)
        x0, x1, y0, y1 = ref
        return np.array([(b[0] - x0) / (x1 - x0), (b[1] - x0) / (x1 - x0), (b[2] - y0) / (y1 - y0), (b[3] - y0) / (y1 - y0)])
    out, ok = {}, True
    for i in range(n):
        name = names[i] if i < len(names) else f'view{i + 1}'
        c, m = concept[:, i * w:(i + 1) * w], model[:, i * w:(i + 1) * w]
        if c.mean() < BAR['seen']:
            print(f'{name}: not shown in the concept'); out[name] = None; continue
        bc, bm = box(c), box(m)
        rc = rm = None
        if whole:
            rc, rm = box(wc[:, i * w:(i + 1) * w]), box(wm[:, i * w:(i + 1) * w])
        if bm is None:
            print(f'{name}: FAIL, the model shows none of it'); out[name] = dict(missing=True); ok = False; continue
        bc, bm = rel(bc, rc), rel(bm, rm)
        cw, ch = bc[1] - bc[0], bc[3] - bc[2]
        mw, mh = bm[1] - bm[0], bm[3] - bm[2]
        sw, sh = mw / cw, mh / ch
        shift = np.hypot((bm[0] + bm[1] - bc[0] - bc[1]) / 2, (bm[2] + bm[3] - bc[2] - bc[3]) / 2) / max(cw, ch)
        good = BAR['size'][0] <= sw <= BAR['size'][1] and BAR['size'][0] <= sh <= BAR['size'][1] and shift <= BAR['shift']
        ok &= bool(good)
        out[name] = dict(width=round(float(sw), 3), height=round(float(sh), 3), shift=round(float(shift), 3), passed=bool(good))
        print(f'{name}: width {sw:.2f}  height {sh:.2f}  shift {shift:.2f}  {"pass" if good else "FAIL"}')
    print('PASS' if ok else 'FAIL')
    json.dump(dict(views=out, passed=ok, bar=BAR), open(path + '.place.json', 'w'), indent=1)
    sys.exit(0 if ok else 1)
