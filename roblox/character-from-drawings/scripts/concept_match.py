"""Does a part sheet stay true to the concept? The bar for every part drawing (character-from-drawings, step 6).

The rule: every part drawing is scored against the concept, and the score is set aside only where two concept views
disagree or the concept cannot show the part; everywhere else the score is relied on. So this is a BAR, not a hint:
a part view that fails is drawn again, unless the failing measure is EXEMPT for one of the reasons below.

It compares the part drawn alone (the sheet) with the SAME part cut out of the concept's whole view at the same angle.
Both are drawings from the same artist and light, so unlike a clay render (form_match.py) their shading can be
compared. Each is masked, cropped to its outline and laid on one grid.
  ratio    the part's height over its width, sheet over concept (1.00 the same); with --rig, sheet over the true
           block (the concept may hide part of the height)
  outline  how far each free edge's waves (the relief along the left and right edges, per twentieth of the height)
           sit from the concept's, in part widths (0 the same)
  forms    the big muscle masses: correlation of the shading's coarse band (sizes 5% to 20% of the width, the band
           a judge we calibrated found to rank builds as a person's eye does) inside the outline (1.00 the same), at the best
           fit within the image tool's wobble (the sheet stretched 0.85 to 1.15 and slid 5% up or down; the height
           itself is judged by ratio)
Bars: ratio 0.90 to 1.10, outline at most 0.035, forms at least 0.60. Calibration in references/concept-match.md.

EXEMPT (printed with the reason; never silently):
  hidden    the concept covers the part (cloth, another part, a held thing): a part cell counts as hidden where the
            concept does not show the part's own colour (--part-color). Over 40% hidden, the whole view is exempt;
            otherwise hidden cells are left out.
            With --shows, a view showing under 35% of the part's height is exempt.
  disagree  the concept's own views disagree: with --mirror (the back view for the front, and the other way round,
            an orthographic pair that must show the same outline flipped), each edge twentieth where the two concept
            views differ by more than the outline bar is left out of the outline check, and if over half differ the
            outline is exempt for that view.
  covered   with --rig W,H (the block's true width and height in studs, W the width this view sees: the depth in
            the side view, about 1.41 x the width at three-quarter) and --shows top|bottom, the concept shows only that
            end of the part (a cuff over the shin's top, the forearm sliding up inside the upper arm): the shown share
            is worked out from the concept crop's own height over width, and only that share of the sheet is compared.
  contact   an edge named --flat (left/right) is a contact face: it must be straight, so it is checked for
            straightness (at most 0.02 widths of wave) instead of against the concept.

Usage: python concept_match.py <concept view png> <x0,y0,x1,y1> <sheet png> [<x0,y0,x1,y1>]
       [--mirror <concept png> <x0,y0,x1,y1>] [--flat left|right] [--part-color R,G,B [--tol 70]] [--skin]
       [--rig W,H] [--shows top|bottom] [--out compare.png]
  --part-color  the part's own colour, the brief's sampled hex as R,G,B (skin, a robot's plating, a sleeve's cloth).
                Without it the concept is cut by a warm light skin test (hue 12 to 42, brightness over 0.42), which
                only fits light warm skin: a dark-skinned, green, blue or metal character, or a sleeved part, then
                reads as hidden (its view exempt) or is not found at all. Always give it for such a character.
                Shading darkens a colour, so a shaded part may need a looser --tol (summed over R, G, B).
Exit 0 PASS or EXEMPT, 1 FAIL.
  The concept box is the part's box in the whole view (the part map, step 4); the sheet box is optional (the whole
  picture if left out; give it when several parts share one sheet). --skin masks the sheet by the part colour too.
Prints the numbers, the exemptions and PASS or FAIL; writes <sheet>.match.json beside --out (or the sheet).
"""
import json, sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_fill_holes, binary_erosion, gaussian_filter, label, binary_opening, affine_transform

BAR = dict(ratio=(0.90, 1.10), outline=0.035, forms=0.60, flat=0.02, hidden=0.40, shown=0.35)
GRID = 160
ROWS = 20


PART = dict(color=None, tol=70)    # set by --part-color and --tol


def skin(rgb):
    """The part's own colour (--part-color, within --tol summed over R, G and B); without it, warm light skin,
    lit or shaded, and not red cloth, gold trim, purple, blue, white fur or the background."""
    if PART['color'] is not None:
        return np.abs(rgb - np.array(PART['color'], float)).sum(2) < PART['tol']
    r, g, b = (rgb[..., i] / 255 for i in range(3))
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    hue = np.where(mx == r, ((g - b) / np.maximum(mx - mn, 1e-6)) % 6, 0) * 60
    return (mx == r) & (hue > 12) & (hue < 42) & (sat > 0.18) & (sat < 0.72) & (mx > 0.42)


def cut(path, box, by_skin):
    rgb = np.asarray(Image.open(path).convert('RGB')).astype(float)
    if box:
        x0, y0, x1, y1 = box
        rgb = rgb[y0:y1, x0:x1]
    sk = skin(rgb)
    if by_skin:
        m = binary_opening(sk, iterations=2)
    else:
        edge = np.concatenate([rgb[:3].reshape(-1, 3), rgb[-3:].reshape(-1, 3), rgb[:, :3].reshape(-1, 3), rgb[:, -3:].reshape(-1, 3)])
        m = np.abs(rgb - np.median(edge, axis=0)).sum(2) > 45
    lab, n = label(m)
    if n == 0:
        sys.exit(f'nothing found in {path} {box}')
    m = binary_fill_holes(lab == 1 + np.argmax(np.bincount(lab.ravel())[1:]))
    ys, xs = np.nonzero(m)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    lum = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2])[y0:y1, x0:x1]
    return dict(lum=lum, m=m[y0:y1, x0:x1], skin=sk[y0:y1, x0:x1] & m[y0:y1, x0:x1], h=y1 - y0, w=x1 - x0)


def grid(a, size, nearest=False):
    return np.asarray(Image.fromarray(a.astype(np.float32)).resize(size, Image.NEAREST if nearest else Image.BILINEAR))


def edges(m):
    """Left and right edge positions per twentieth of the height, in widths, as relief about their own median."""
    h, w = m.shape
    L, R = [], []
    for k in range(ROWS):
        rows = m[int(h * (0.05 + 0.9 * k / ROWS)):max(int(h * (0.05 + 0.9 * (k + 1) / ROWS)), int(h * (0.05 + 0.9 * k / ROWS)) + 1)]
        cols = np.nonzero(rows.any(0))[0]
        L.append(-(cols.min() if len(cols) else 0) / w)      # outward positive
        R.append((cols.max() + 1 if len(cols) else w) / w)
    L, R = np.array(L), np.array(R)
    return L - np.median(L), R - np.median(R)


def coarse(lum, m):
    w = lum.shape[1]
    fill = np.where(m, lum, lum[m].mean())
    band = gaussian_filter(fill, 0.05 * w / 2.355 * 2) - gaussian_filter(fill, 0.20 * w / 2.355 * 2)
    return band


def run(a):
    concept, cbox = a.pop(0), [int(v) for v in a.pop(0).split(',')]
    sheet = a.pop(0)
    sbox = [int(v) for v in a.pop(0).split(',')] if a and not a[0].startswith('--') else None
    mirror, flat, out, by_skin, rig, shows = None, None, None, False, None, 'all'
    while a:
        f = a.pop(0)
        if f == '--mirror': mirror = (a.pop(0), [int(v) for v in a.pop(0).split(',')])
        elif f == '--flat': flat = a.pop(0)
        elif f == '--out': out = a.pop(0)
        elif f == '--skin': by_skin = True
        elif f == '--rig': rig = [float(v) for v in a.pop(0).split(',')]
        elif f == '--shows': shows = a.pop(0)
        elif f == '--part-color': PART['color'] = [int(v) for v in a.pop(0).split(',')]
        elif f == '--tol': PART['tol'] = int(a.pop(0))
    C, S = cut(concept, cbox, True), cut(sheet, sbox, by_skin)
    res, exempt = {}, []
    res['ratio'] = round((S['h'] / S['w']) / ((rig[1] / rig[0]) if rig else (C['h'] / C['w'])), 3)
    if rig and shows != 'all':
        frac = min(1.0, (C['h'] / C['w']) / (rig[1] / rig[0]))
        n = max(8, round(S['h'] * frac))
        sl = slice(0, n) if shows == 'top' else slice(S['h'] - n, S['h'])
        S = dict(lum=S['lum'][sl], m=S['m'][sl], skin=S['skin'][sl], h=n, w=S['w'])
        res['shown'] = round(frac, 3)
        if frac < BAR['shown']:
            exempt.append(f'whole view: the concept shows only {frac:.0%} of the part')

    size = (GRID, max(8, round(GRID * C['h'] / C['w'])))
    cm, sm = grid(C['m'], size, True) > 0.5, grid(S['m'], size, True) > 0.5
    hidden = 1 - (grid(C['skin'], size, True) > 0.5).sum() / max(cm.sum(), 1)
    res['hidden'] = round(float(hidden), 3)

    cl, cr = edges(C['m']); sl, sr = edges(S['m'])
    ok = np.ones(ROWS, bool)
    if mirror:
        Mi = cut(mirror[0], mirror[1], True)
        ml, mr = edges(Mi['m'][:, ::-1])
        dis = (np.abs(ml - cl) > BAR['outline']) | (np.abs(mr - cr) > BAR['outline'])
        ok &= ~dis
        res['disagree_rows'] = int(dis.sum())
        if dis.sum() > ROWS / 2:
            exempt.append(f'outline: the concept\'s mirrored views differ in {dis.sum()} of {ROWS} rows')
    diffs = []
    for side, c, s in (('left', cl, sl), ('right', cr, sr)):
        if flat == side:
            res['flat_' + side] = round(float(np.abs(s).max()), 3)
            continue
        if ok.any():
            diffs.append(np.abs(c - s)[ok])
    res['outline'] = round(float(np.mean(np.concatenate(diffs))), 3) if diffs else None

    if hidden > BAR['hidden']:
        exempt.append(f'whole view: the concept hides {hidden:.0%} of the part')
    cb, sb = coarse(grid(C['lum'], size), cm), coarse(grid(S['lum'], size), sm)
    inside = binary_erosion(cm & sm, iterations=max(2, GRID // 40)) & (grid(C['skin'], size, True) > 0.5)
    best = (None, 1, 0)
    for st in np.arange(0.85, 1.151, 0.03):            # the height is judged by ratio; the forms at their best fit
        for dy in np.arange(-0.05, 0.051, 0.01):         # within the image tool's wobble (stretch and slide)
            H = sb.shape[0]
            t = lambda a, o=0: affine_transform(a, np.diag([1 / st, 1]), offset=[H / 2 - (H / 2 + dy * H) / st, 0], order=o, cval=0)
            sb2, sm2 = t(sb, 1), t(sm.astype(float)) > 0.5
            ins = binary_erosion(cm & sm2, iterations=max(2, GRID // 40)) & (grid(C['skin'], size, True) > 0.5)
            if ins.sum() < 0.5 * cm.sum():
                continue
            x, y = cb[ins] - cb[ins].mean(), sb2[ins] - sb2[ins].mean()
            r = float((x * y).sum() / np.sqrt((x * x).sum() * (y * y).sum() + 1e-9))
            if best[0] is None or r > best[0]:
                best = (r, st, dy)
    res['forms'] = None if best[0] is None else round(best[0], 3)
    res['fit'] = dict(stretch=round(float(best[1]), 2), slide=round(float(best[2]), 2))
    if res['forms'] is None:                             # never silently: say the forms were not judged
        exempt.append('forms: under half the part comparable at every fit (not judged)')

    fails = []
    whole = any(e.startswith('whole view') for e in exempt)
    if (not whole or rig) and not BAR['ratio'][0] <= res['ratio'] <= BAR['ratio'][1]:
        fails.append('ratio')                    # the true block's proportions hold even where the concept hides the part
    if not whole:
        if res['outline'] is not None and not any(e.startswith('outline') for e in exempt) and res['outline'] > BAR['outline']: fails.append('outline')
        if res['forms'] is not None and res['forms'] < BAR['forms']: fails.append('forms')
    if flat and res.get('flat_' + flat, 0) > BAR['flat']: fails.append('flat ' + flat)
    res['exempt'], res['fails'] = exempt, fails
    res['verdict'] = 'FAIL' if fails else ('EXEMPT' if whole else 'PASS')

    if out:
        def pic(b, m):
            v = np.clip(128 + b * 4, 0, 255) * m
            return Image.fromarray(v.astype(np.uint8)).resize((size[0] * 2, size[1] * 2))
        p = Image.new('L', (size[0] * 4 + 20, size[1] * 2), 40)
        p.paste(pic(cb, cm), (0, 0)); p.paste(pic(sb, sm), (size[0] * 2 + 20, 0)); p.save(out)
    print(json.dumps(res))
    dst = (out or sheet).rsplit('.', 1)[0] + '.match.json'
    json.dump(res, open(dst, 'w'), indent=1)
    return res


if __name__ == '__main__':
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    r = run(sys.argv[1:])
    print(r['verdict'], '(' + ', '.join(r['fails'] + r['exempt']) + ')' if r['fails'] or r['exempt'] else '')
    sys.exit(1 if r['verdict'] == 'FAIL' else 0)
