"""views_agree.py: do the concept's views show the same creature? Python 3 with Pillow (no other libraries).

A turntable's front and back views are mirror images in outline, and so are its left and right views. This tool cuts
each view's silhouette from its plain light grey backdrop, mirrors the back (and the right), scales each pair to the
same height, slides them side to side to where they overlap best, and reports how much the two outlines overlap
(intersection over union: 1.0 is a perfect match) and the rows where they differ.

Usage:
  python views_agree.py --front F.png --back B.png [--left L.png --right R.png] [--bar 0.85] [--tol 24] [--out DIR]
  Give at least one pair (front and back, or left and right).
  --bar  the overlap a pair needs to pass (default 0.85)
  --tol  how far (0 to 255, largest channel difference) a pixel may be from the backdrop and still count as
         backdrop (default 24)
  --out  a folder to write one picture per pair: grey where both agree, red where only the first view has body,
         blue where only the mirrored second view has body

Exit code 0 when every pair passes, 1 when one fails, 2 when the command was not understood.

Notes:
- The bar of 0.85 is a starting point. Generated views always differ a little; look at the rows it names and judge
  by eye. Raise or lower the bar for your own style and say so.
- The backdrop colour is read from the picture's top edge and side edges. A dark ground shadow, a floor line or a
  label touching the creature counts as body: crop it out or raise --tol.
- Each pair is scaled to the same height, so the score compares shape, not size. The raw heights are printed so you
  can see when one view was drawn bigger or smaller.
- It compares outlines only. Colours and details inside the outline are for your eye.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageOps

WORK = 512        # pictures are shrunk to at most this many pixels a side before the flood fill (speed)
HEIGHT = 400      # each pair is compared at this height
ROW_SHARE = 0.25  # a row is named when more than this share of its outline pixels disagree...
MIN_PIXELS = 0.02 # ...and the disagreeing pixels are at least this share of the picture's width
MIN_ROWS = 4      # a band thinner than this many rows (of HEIGHT) is edge noise and is not named


def backdrop_colour(im):
    """The median colour of the top row and the left and right columns."""
    w, h = im.size
    px = im.load()
    edge = [px[x, 0] for x in range(w)] + [px[0, y] for y in range(h)] + [px[w - 1, y] for y in range(h)]
    return tuple(sorted(c[i] for c in edge)[len(edge) // 2] for i in range(3))


def silhouette(path, tol):
    """A black and white mask (255 = body) and its raw height in pixels of the original picture."""
    im = Image.open(path).convert('RGB')
    scale = min(1.0, WORK / max(im.size))
    if scale < 1.0:
        im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.BILINEAR)
    bg = backdrop_colour(im)
    diff = ImageChops.difference(im, Image.new('RGB', im.size, bg))
    r, g, b = diff.split()
    far = ImageChops.lighter(ImageChops.lighter(r, g), b)
    mask = far.point(lambda v: 255 if v > tol else 0)
    # Backdrop is what is near the backdrop colour AND connected to the edge, so light parts inside the body stay body.
    w, h = mask.size
    px = mask.load()
    for x, y in [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)] + \
                [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]:
        if px[x, y] == 0:
            ImageDraw.floodfill(mask, (x, y), 128, thresh=0)
    mask = mask.point(lambda v: 0 if v == 128 else 255)
    box = mask.getbbox()
    if box is None:
        return None, 0
    return mask.crop(box), round((box[3] - box[1]) / scale)


def to_height(mask, height):
    w = max(1, round(mask.width * height / mask.height))
    return mask.resize((w, height), Image.BILINEAR).point(lambda v: 255 if v >= 128 else 0)


def centre_on(mask, width):
    canvas = Image.new('L', (width, mask.height), 0)
    canvas.paste(mask, ((width - mask.width) // 2, 0))
    return canvas


def count(mask):
    return mask.histogram()[255]


def bands(rows):
    """[(first, last)] runs of consecutive row numbers."""
    out = []
    for y in rows:
        if out and y == out[-1][1] + 1:
            out[-1][1] = y
        else:
            out.append([y, y])
    return out


def compare(name, first, second, args):
    a, ha = silhouette(first, args.tol)
    b, hb = silhouette(second, args.tol)
    if a is None or b is None:
        print(f'FAIL    {name}: no creature found in {first if a is None else second} (is the backdrop plain?)')
        return False
    b = ImageOps.mirror(b)
    a, b = to_height(a, HEIGHT), to_height(b, HEIGHT)
    # Line the two up side to side where they overlap best (an extra wing in one view must not shift the body).
    width = max(a.width, b.width) * 2
    a = centre_on(a, width)
    best = None
    for shift in range(-width // 4, width // 4 + 1, 2):
        moved = Image.new('L', (width, HEIGHT), 0)
        moved.paste(b, ((width - b.width) // 2 + shift, 0))
        either = count(ImageChops.lighter(a, moved))
        iou = count(ImageChops.darker(a, moved)) / either if either else 0.0
        if best is None or iou > best[0]:
            best = (iou, moved)
    iou, b = best
    box = ImageChops.lighter(a, b).getbbox()
    a, b, width = a.crop((box[0], 0, box[2], HEIGHT)), b.crop((box[0], 0, box[2], HEIGHT)), box[2] - box[0]
    good = iou >= args.bar
    print(('ok      ' if good else 'FAIL    ') + f'{name}: overlap {iou:.3f} (bar {args.bar})')
    ratio = min(ha, hb) / max(ha, hb) if max(ha, hb) else 1.0
    print(f'info    {name}: raw heights {ha} and {hb} pixels' +
          ('' if ratio >= 0.95 else ' (drawn at different sizes: the score compares shape only)'))
    only_a = ImageChops.subtract(a, b)
    only_b = ImageChops.subtract(b, a)
    pa, pb, pu = only_a.load(), only_b.load(), ImageChops.lighter(a, b).load()
    named = []
    for y in range(HEIGHT):
        union = sum(1 for x in range(width) if pu[x, y])
        off_a = sum(1 for x in range(width) if pa[x, y])
        off_b = sum(1 for x in range(width) if pb[x, y])
        if union and (off_a + off_b) / union > ROW_SHARE and off_a + off_b >= MIN_PIXELS * width:
            named.append((y, off_a, off_b))
    first_name, second_name = name.split(' vs ')
    for lo, hi in bands([y for y, _, _ in named]):
        if hi - lo + 1 < MIN_ROWS:
            continue
        extra_a = sum(o for y, o, _ in named if lo <= y <= hi)
        extra_b = sum(o for y, _, o in named if lo <= y <= hi)
        side = first_name if extra_a >= extra_b else second_name
        print(f'differ  {name}: rows {100 * lo // HEIGHT}% to {100 * hi // HEIGHT}% down from the top, '
              f'mostly extra body in the {side}')
    if not named:
        print(f'info    {name}: no row differs by more than {int(ROW_SHARE * 100)}%')
    if args.out:
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        pic = Image.new('RGB', (width, HEIGHT), (235, 235, 235))
        pic.paste((150, 150, 150), mask=ImageChops.darker(a, b))
        pic.paste((220, 40, 40), mask=only_a)
        pic.paste((40, 80, 220), mask=only_b)
        file = out / (name.replace(' vs mirrored ', '-vs-') + '.png')
        pic.save(file)
        print(f'info    {name}: picture {file}')
    return good


def main():
    p = argparse.ArgumentParser(add_help=False)
    for k in ('front', 'back', 'left', 'right', 'out'):
        p.add_argument('--' + k)
    p.add_argument('--bar', type=float, default=0.85)
    p.add_argument('--tol', type=int, default=24)
    p.add_argument('-h', '--help', action='store_true')
    try:
        args = p.parse_args()
    except SystemExit:
        print(__doc__)
        return 2
    pairs = [(f'front vs mirrored back', args.front, args.back), (f'left vs mirrored right', args.left, args.right)]
    pairs = [pr for pr in pairs if pr[1] and pr[2]]
    if args.help or not pairs:
        print(__doc__)
        return 2
    ok = True
    for name, first, second in pairs:
        ok &= compare(name, first, second, args)
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
