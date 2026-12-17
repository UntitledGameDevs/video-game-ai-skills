"""Did the painted texture follow the colour-by-number template?

    python texture_check.py <template.png> <painted.png> <texture key.json> [--column <name>] [--set plaster=#A3B386 ...] [--out sheet.png]

For every material area of the template (pixels of one key colour, shrunk 3 px from its edges):
- colour: the painted median is within the slot's target colour (CIELAB distance <= 22) and nearer to its own slot than to any other
  slot used on this template (so wood was not painted as iron);
- painted, not flat: some variation inside the area (lightness spread >= 1.5), and not still the key colour;
- in place: at least 92% of the area's pixels are nearer its own target than any other slot's target (the paint did not shift);
- unused grey stays grey-ish (warn only).
The painted picture is resized to the template's size first. Exit 1 on any FAIL. Writes a sheet: template | painted | per slot target vs got.
The colour column is the key's own unless --column names one (texkey.py).
"""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import texkey
from colorlab import rgb_to_lab


def hex2rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def shrink(mask, n):
    m = mask.copy()
    for _ in range(n):
        m = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
    return m


def main():
    a = sys.argv[1:]
    tpl_p, pnt_p, key_p = a[0], a[1], a[2]
    out = a[a.index('--out') + 1] if '--out' in a else None
    key, key_doc = texkey.load(key_p)
    base_col = texkey.column(key_doc)
    biome = next((a[a.index(f) + 1] for f in ('--column', '--biome') if f in a), None) or base_col or 'colour'
    target = lambda s: texkey.colour(key[s], biome, base_col)   # the colour a slot is painted in, in this column
    tpl_im = Image.open(tpl_p).convert('RGB')
    tpl = np.asarray(tpl_im).astype(int)
    pnt_im = Image.open(pnt_p).convert('RGB').resize(tpl_im.size, Image.LANCZOS)
    pnt = np.asarray(pnt_im).astype(float)
    lab = rgb_to_lab(pnt)

    used = []
    for s, k in key.items():
        kc = hex2rgb(k['key']).astype(int)
        m = np.all(np.abs(tpl - kc) <= 6, axis=2)
        if m.sum() >= 50:
            used.append((s, m))
    if not used:
        print('FAIL no key colours found in the template: is it a --by-material template?')
        sys.exit(1)
    # --set plaster=#A3B386: this asset's own target colour for a slot
    for i, v in enumerate(a):
        if v == '--set' and i + 1 < len(a):
            s_, h_ = a[i + 1].split('=')
            key[s_][biome] = h_
    targets = {s: rgb_to_lab(hex2rgb(target(s))) for s, _ in used}
    rows, fails = [], 0
    for s, m in used:
        if key[s].get('skip_check'):
            rows.append((s, 'SKIP', 'glow: set in Roblox', None, None))
            continue
        core = shrink(m, 3)
        if core.sum() < 30:
            core = m
        px = lab[core]
        med = np.median(px, 0)
        d_own = float(np.linalg.norm(med - targets[s]))
        others = {o: float(np.linalg.norm(med - t)) for o, t in targets.items() if o != s and not key[o].get('skip_check')}
        nearest_other = min(others.items(), key=lambda kv: kv[1]) if others else (None, 1e9)
        spread = float(np.std(px[:, 0]))
        keyleft = float(np.linalg.norm(med - rgb_to_lab(hex2rgb(key[s]['key']))))
        # in place: per pixel, own target nearer than every other target
        own = np.linalg.norm(px - targets[s], axis=1)
        closer = np.ones(len(px), bool)
        for o, t in targets.items():
            if o == s or key[o].get('skip_check'):
                continue
            closer &= own <= np.linalg.norm(px - t, axis=1) + 4
        inplace = float(closer.mean())
        why = []
        if d_own > 22:
            why.append('colour %.0f off the target' % d_own)
        if nearest_other[1] < d_own:
            why.append('looks more like %s' % nearest_other[0])
        if spread < 1.5:
            why.append('flat, not painted')
        # unpainted = the template's own flat fill is still there. Read by PIXELS, not by the middle colour: a slot whose own
        # target sits near its key (a plank #CD6927 against the key #F58231) paints on target and lands within 8 of the key,
        # so real painted wood would fail on the middle colour alone.
        raw = pnt[core]
        keyshare = float((np.abs(raw - hex2rgb(key[s]['key'])).max(1) <= 10).mean())
        if keyleft < 8 and keyshare >= 0.5:
            why.append('still the key colour (%.0f%% of the area)' % (keyshare * 100))
        if inplace < 0.92:
            why.append('only %.0f%% of the area reads as %s' % (inplace * 100, s))
        lv = 'FAIL' if why else 'PASS'
        fails += lv == 'FAIL'
        medrgb = np.median(pnt[core], 0)
        rows.append((s, lv, '; '.join(why) or 'colour %.0f off, spread %.1f, %.0f%% in place' % (d_own, spread, inplace * 100), medrgb, int(m.sum())))
    grey = np.all(np.abs(tpl - 127) <= 3, axis=2)
    if grey.sum() > 100:
        g = np.median(pnt[shrink(grey, 3)], 0) if shrink(grey, 3).sum() else np.median(pnt[grey], 0)
        if np.max(np.abs(g - 127)) > 40:
            rows.append(('unused', 'WARN', 'the unused grey was painted over (harmless if nothing maps there)', g, int(grey.sum())))
    for s, lv, txt, _, n in rows:
        print('%-4s %-11s %s%s' % (lv, s, txt, '' if n is None else '  (%d px)' % n))
    print('%d slots, %d FAIL' % (len(rows), fails))

    if out:
        W = tpl_im.size[0]
        T = 512
        t1 = tpl_im.resize((T, T))
        t2 = pnt_im.resize((T, T))
        H = max(T, 40 + 34 * len(rows))
        sheet = Image.new('RGB', (T * 2 + 560, H + 30), 'white')
        sheet.paste(t1, (0, 30))
        sheet.paste(t2, (T, 30))
        d = ImageDraw.Draw(sheet)
        try:
            f = ImageFont.truetype('arial.ttf', 15)
        except OSError:
            f = ImageFont.load_default()
        d.text((4, 6), 'template (colour by number)', fill='black', font=f)
        d.text((T + 4, 6), 'painted', fill='black', font=f)
        for i, (s, lv, txt, medrgb, n) in enumerate(rows):
            y = 40 + i * 34
            x = 2 * T + 10
            if s in key:
                d.rectangle([x, y, x + 24, y + 24], fill=key[s]['key'])
                d.rectangle([x + 28, y, x + 52, y + 24], fill=target(s))
            if medrgb is not None:
                d.rectangle([x + 56, y, x + 80, y + 24], fill=tuple(int(v) for v in medrgb))
            col = {'PASS': (30, 120, 40), 'FAIL': (200, 30, 30), 'WARN': (220, 130, 0), 'SKIP': (110, 110, 110)}[lv]
            d.text((x + 88, y + 4), '%s %s' % (lv, s), fill=col, font=f)
        d.text((2 * T + 10, 12), 'key | target | painted', fill='black', font=f)
        sheet.save(out)
        print('sheet:', out)
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
