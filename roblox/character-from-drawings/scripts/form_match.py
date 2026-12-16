"""Does the built part carry the drawing's carved forms? (character-from-drawings, step 9, carved blocks only)

The outline check cannot see inside the outline: a flat box with two balls stuck on top has the same outline as a
box with full muscles carved into it (an earlier run's first arm did exactly that). This compares the shading INSIDE the
outline of a drawn view with a CLAY render of the built part (no paint, so painted lumps cannot pass for carving),
made on the same locked camera under the sheet's light (soft key from the front left and above, as the drawing).

Both pictures: one part on a plain background. Each is masked, cropped to its outline and laid on the same grid; the
shading is reduced to its forms (a band of sizes from 1.5% to 8% of the width, so the light's overall fall-off and
the fine texture drop out) and compared inside the outline, away from its edge:
  forms   how alike the two pictures' forms are (correlation, 1.00 the same, 0 unrelated)
  depth   how strong the render's forms are over the drawing's (1.00 as strong; a flat box is near 0)
Bars: forms at least 0.50, depth 0.50 to 2.00, on every drawn view. Calibration: a flat box with two balls
scored forms -0.06, a good arm against its own drawing 0.56, a render against a different arm's drawing 0.36 to 0.43.
Not for hair, fur or cloud puffs: their shading lines up only lock for lock, so even good hair fails it.

Usage: python form_match.py <drawing.png> <clay-render.png> [--diff 60] [--out <compare.png>]
Prints the two numbers and PASS or FAIL; with --out writes the two form maps side by side.
"""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import binary_fill_holes, binary_erosion, gaussian_filter

BAR = dict(forms=0.50, depth=(0.50, 2.00))
GRID = 256

def load(path, diff):
    rgb = np.asarray(Image.open(path).convert('RGB')).astype(float)
    edge = np.concatenate([rgb[:4].reshape(-1, 3), rgb[-4:].reshape(-1, 3), rgb[:, :4].reshape(-1, 3), rgb[:, -4:].reshape(-1, 3)])
    m = np.abs(rgb - np.median(edge, axis=0)).sum(2) > diff
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))) > 127
    m = binary_fill_holes(m)
    ys, xs = np.nonzero(m)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    lum = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2])[y0:y1, x0:x1]
    h, w = y1 - y0, x1 - x0
    size = (GRID, max(8, round(GRID * h / w)))
    lum = np.asarray(Image.fromarray(lum.astype(np.float32)).resize(size, Image.BILINEAR))
    m = np.asarray(Image.fromarray((m[y0:y1, x0:x1] * 255).astype(np.uint8)).resize(size, Image.NEAREST)) > 127
    return lum, m

def forms(lum, m):
    v = lum[m]
    z = np.where(m, (lum - v.mean()) / (v.std() + 1e-6), 0.0)
    w = np.where(m, 1.0, 0.0)
    def blur(s):
        return gaussian_filter(z, s) / np.maximum(gaussian_filter(w, s), 1e-3)
    return blur(0.015 * GRID) - blur(0.08 * GRID)

if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 2 or a[0] in ('-h', '--help'):
        sys.exit(__doc__)
    d_path, r_path = a.pop(0), a.pop(0); diff = 60; out = None
    while a:
        f = a.pop(0)
        if f == '--diff': diff = int(a.pop(0))
        elif f == '--out': out = a.pop(0)
    dl, dm = load(d_path, diff)
    rl, rm = load(r_path, diff)
    if rl.shape != dl.shape:
        rl = np.asarray(Image.fromarray(rl.astype(np.float32)).resize(dl.shape[::-1], Image.BILINEAR))
        rm = np.asarray(Image.fromarray((rm * 255).astype(np.uint8)).resize(dl.shape[::-1], Image.NEAREST)) > 127
    inner = binary_erosion(dm & rm, iterations=max(2, round(0.05 * GRID)))
    fd, fr = forms(dl, dm), forms(rl, rm)
    a_, b_ = fd[inner], fr[inner]
    r = float(np.corrcoef(a_, b_)[0, 1]) if a_.std() > 0 and b_.std() > 0 else 0.0
    depth = float(b_.std() / (a_.std() + 1e-6))
    ok = r >= BAR['forms'] and BAR['depth'][0] <= depth <= BAR['depth'][1]
    note = '  (the drawing has no shading inside its outline: nothing to compare)' if a_.std() < 1e-3 else ''
    if note: depth = 0.0
    print(f'forms {r:.2f}  depth {depth:.2f}  {"PASS" if ok else "FAIL"}{note}')
    if out:
        def img(f):
            f = np.clip(128 + f * 60, 0, 255) * inner
            return Image.fromarray(f.astype(np.uint8))
        o = Image.new('L', (dl.shape[1] * 2 + 10, dl.shape[0]), 0)
        o.paste(img(fd), (0, 0)); o.paste(img(fr), (dl.shape[1] + 10, 0)); o.save(out)
    sys.exit(0 if ok else 1)
