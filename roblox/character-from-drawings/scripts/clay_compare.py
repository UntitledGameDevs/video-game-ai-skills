"""Lay a part's drawings beside its clay renders and score each view with form_match (character-from-drawings, step 9).

One clear picture for the eye and the user: the drawing on top, the clay render under it, each view at the same
size, its forms and depth numbers written under it, PASS or FAIL. Only front, back, left (side) and right are
scored; a three-quarter is never scored.

Usage: python clay_compare.py <drawings dir> <clay dir> <out.png> [--title "<text>"]
  <drawings dir> holds the part's views as front.png, side.png (or left.png), right.png (or inner.png), back.png.
  <clay dir> holds clay-front.png, clay-side.png, clay-right.png, clay-back.png (clay_muscles.py writes front, side
  and back; render a right or inner view yourself if the part needs it).
Prints one line per view and writes <clay dir>/compare.json. Exit 0 only when every drawn view passes form_match.
"""
import sys, os, json, subprocess
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
if len(args) < 3:
    print(__doc__); sys.exit(2)
ddir, cdir, out = args[:3]; title = args[args.index('--title') + 1] if '--title' in args else 'drawing (top) vs clay build (bottom)'
# four sides only; a three-quarter drawing is a reference for the eye, never scored
VIEWS = [('front', ['front']), ('side', ['side', 'left']), ('right', ['right', 'inner']), ('back', ['back'])]
try:
    font = ImageFont.truetype('arialbd.ttf', 26); small = ImageFont.truetype('arialbd.ttf', 22)
except OSError:
    font = small = ImageFont.load_default()
H = 520; cols = []; res = {}; ok = True
for view, names in VIEWS:
    dpath = next((os.path.join(ddir, n + '.png') for n in names if os.path.exists(os.path.join(ddir, n + '.png'))), None)
    cpath = os.path.join(cdir, f'clay-{view}.png')
    if not dpath or not os.path.exists(cpath):
        continue
    r = subprocess.run([sys.executable, os.path.join(HERE, 'form_match.py'), dpath, cpath], capture_output=True, text=True)
    line = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else 'no result'
    passed = r.returncode == 0; ok &= passed
    nums = line.split(); res[view] = {'forms': float(nums[1]), 'depth': float(nums[3]), 'pass': passed} if len(nums) >= 4 else {'line': line, 'pass': False}
    print(f'{view:8s} {line}')
    tiles = []
    for p in (dpath, cpath):
        im = Image.open(p).convert('RGB'); im = im.resize((round(im.width * H / im.height), H)); tiles.append(im)
    wcol = max(t.width for t in tiles)
    col = Image.new('RGB', (wcol + 20, 2 * H + 110), (41, 41, 46)); dr = ImageDraw.Draw(col)
    col.paste(tiles[0], ((wcol + 20 - tiles[0].width) // 2, 40)); col.paste(tiles[1], ((wcol + 20 - tiles[1].width) // 2, H + 50))
    dr.text((10, 8), view, font=font, fill=(255, 255, 255))
    dr.text((10, 2 * H + 62), line, font=small, fill=(120, 230, 120) if passed else (255, 120, 120))
    cols.append(col)
if not cols:
    print('nothing to compare'); sys.exit(2)
W = sum(c.width for c in cols)
sheet = Image.new('RGB', (W, cols[0].height + 60), (41, 41, 46)); ImageDraw.Draw(sheet).text((12, 14), title, font=font, fill=(255, 255, 255))
x = 0
for c in cols:
    sheet.paste(c, (x, 60)); x += c.width
sheet.save(out); json.dump(res, open(os.path.join(cdir, 'compare.json'), 'w'), indent=1)
print('ALL PASS' if ok else 'FAIL', '->', out); sys.exit(0 if ok else 1)
