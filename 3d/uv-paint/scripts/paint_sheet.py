"""The guide, the painting and the painted model side by side at one scale, a row per revision.

The hand-over picture of a paint pass: what the painter was given, what came back, and what it looks like on the model, so a
change between two revisions can be judged by eye. Like the before and after pictures of a haircut: they only compare when both
are taken from the same place in the same light, so the renders come from paint_look.py's saved camera and light (its
look.json), never from a fresh angle.

    python paint_sheet.py <sheet.png> --guide <template or edge guide.png> --painted <painting.png>
                          --render <front.png> [--render <back.png> ...] [--label "pass 1, first result"] [--height 512]

The guide and the painting are drawn at the same size (one scale); every render is fitted to the same height. When <sheet.png>
already exists the new row goes UNDER the rows already there: one sheet holds an asset's whole paint history.
Last line `paint_sheet: PASS (<rows> row(s)) -> <sheet.png>`; exit 1 when a picture is missing. Pillow only.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont


def main(a):
    if not a or a[0].startswith('--'):
        print(__doc__)
        sys.exit(2)
    out, guide, painted, renders, label, H = a[0], None, None, [], '', 512
    i = 1
    while i < len(a):
        if a[i] in ('--guide', '--painted', '--render', '--label', '--height') and i + 1 < len(a):
            v = a[i + 1]
            if a[i] == '--guide':
                guide = v
            elif a[i] == '--painted':
                painted = v
            elif a[i] == '--render':
                renders.append(v)
            elif a[i] == '--label':
                label = v
            else:
                H = int(v)
            i += 2
        else:
            print('paint_sheet: FAIL (unknown option %s)' % a[i])
            sys.exit(1)
    missing = [n for n, p in (('--guide', guide), ('--painted', painted), ('--render', renders[0] if renders else None)) if not p]
    missing += [p for p in [guide, painted] + renders if p and not os.path.isfile(p)]
    if missing:
        print('paint_sheet: FAIL (missing: %s)' % ', '.join(missing))
        sys.exit(1)
    try:
        font = ImageFont.truetype('arial.ttf', 15)
    except OSError:
        font = ImageFont.load_default()
    panels = [('guide: ' + os.path.basename(guide), Image.open(guide).convert('RGB').resize((H, H), Image.LANCZOS)),
              ('painted: ' + os.path.basename(painted), Image.open(painted).convert('RGB').resize((H, H), Image.LANCZOS))]
    for r in renders:
        im = Image.open(r).convert('RGBA')
        bg = Image.new('RGBA', im.size, (46, 48, 54, 255))
        bg.alpha_composite(im)
        panels.append(('on the model: ' + os.path.basename(r), bg.convert('RGB').resize((max(1, round(im.size[0] * H / im.size[1])), H), Image.LANCZOS)))
    gap, top = 8, 48
    W = sum(p.size[0] for _, p in panels) + gap * (len(panels) + 1)
    row = Image.new('RGB', (W, H + top + gap), 'white')
    d = ImageDraw.Draw(row)
    d.text((gap, 4), label or 'paint pass', fill='black', font=font)
    x = gap
    for name, im in panels:
        d.text((x, 26), name[:max(8, im.size[0] // 8)], fill=(70, 70, 70), font=font)
        row.paste(im, (x, top))
        x += im.size[0] + gap
    rows = 1
    if os.path.isfile(out):
        old = Image.open(out).convert('RGB')
        rows = old.size[1] // (H + top + gap) + 1
        sheet = Image.new('RGB', (max(old.size[0], W), old.size[1] + row.size[1]), 'white')
        sheet.paste(old, (0, 0))
        sheet.paste(row, (0, old.size[1]))
    else:
        sheet = row
    sheet.save(out)
    print('paint_sheet: PASS (%d row(s)) -> %s' % (rows, out))


if __name__ == '__main__':
    main(sys.argv[1:])
