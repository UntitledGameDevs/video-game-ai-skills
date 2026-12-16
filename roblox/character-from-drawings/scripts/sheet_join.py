"""Piece separate one-view pictures into one labelled sheet (character-from-drawings, steps 3 and 6).

Nothing is drawn or changed: each view is scaled to the same height and laid left to right, its label under it.

Usage: python sheet_join.py <sheet.png> <label>=<picture.png> [<label>=<picture.png> ...] [--height 600] [--title "text"]
  e.g. python sheet_join.py UpperArm-sheet.png front=ua-front.png side=ua-side.png back=ua-back.png right=ua-right.png
Prints the sheet's size. Exit 2 on bad input.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont


def font(size):
    for name in ('DejaVuSans-Bold.ttf', 'arialbd.ttf', 'Arial Bold.ttf'):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def main(argv):
    if len(argv) < 2 or argv[0] in ('-h', '--help'):
        print(__doc__); return 2
    out = argv.pop(0); H = 600; title = None; views = []
    while argv:
        a = argv.pop(0)
        if a == '--height':
            H = int(argv.pop(0))
        elif a == '--title':
            title = argv.pop(0)
        elif '=' in a:
            label, path = a.split('=', 1)
            if not os.path.isfile(path):
                print('no such picture:', path); return 2
            views.append((label, path))
        else:
            print(f"don't understand '{a}'"); return 2
    if not views:
        print('no views given'); return 2
    f = font(max(14, H // 22))
    pics = []
    for label, path in views:
        im = Image.open(path).convert('RGB')
        pics.append((label, im.resize((max(1, round(im.width * H / im.height)), H))))
    top = (H // 10) if title else 0
    W = sum(p.width for _, p in pics) + 20 * (len(pics) + 1)
    sheet = Image.new('RGB', (W, H + top + H // 8 + 20), (40, 42, 48))
    d = ImageDraw.Draw(sheet)
    if title:
        d.text((20, 10), title, font=f, fill=(255, 255, 255))
    x = 20
    for label, p in pics:
        sheet.paste(p, (x, top + 10))
        d.text((x, top + H + 18), label, font=f, fill=(230, 230, 230))
        x += p.width + 20
    sheet.save(out)
    print(f'SHEET {out} {sheet.width}x{sheet.height}, {len(pics)} views')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
