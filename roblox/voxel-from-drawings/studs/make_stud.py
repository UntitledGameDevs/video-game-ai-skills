"""Draw the stud texture: one brick face with one raised SQUARE stud (rounded corners, bevelled edges), shaded in
white and black only on a see-through background, so it works over any colour (the part's own colour shows through).
Light falls on the top and left bevels, shade on the bottom and right, and the stud throws a soft shadow down and to
the right. There is no seam round the brick face, so the tiles join without a visible square outline.

Usage (Python 3 with Pillow):
  python make_stud.py
writes, beside this script:
  stud.png        the see-through overlay (for a Roblox Texture on a Part)
  stud_mesh.png   the same flattened onto light grey (for a mesh, where the picture MULTIPLIES the colour)

The image is 512 pixels a side, drawn at twice that and scaled down so every edge is smooth.
"""
import pathlib

from PIL import Image, ImageFilter

OUT = 512        # pixels per brick face in the saved image
SS = 2           # drawn at SS x OUT, then scaled down: smooth, anti-aliased edges
N = OUT * SS     # the drawing's size
K = N / 128      # the pixel sizes below were tuned at 128; they scale with the drawing
SIDE = 0.56      # the stud is about 56 % of the brick wide
ROUND = 0.22     # corner rounding, as a share of the stud's side
BEVEL = 0.16     # bevel width, as a share of the stud's side


def rounded_inside(x, y, x0, y0, x1, y1, r):
    """How far inside a rounded square a point is (pixels; negative = outside)."""
    cx = min(max(x, x0 + r), x1 - r)
    cy = min(max(y, y0 + r), y1 - r)
    d_corner = r - ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
    return min(d_corner, x - x0, x1 - x, y - y0, y1 - y) if (x0 <= x <= x1 and y0 <= y <= y1) else -1


s = N * SIDE
x0 = y0 = (N - s) / 2
x1 = y1 = x0 + s
r, bev = s * ROUND, s * BEVEL

# the soft shadow the stud throws down and to the right
shadow = Image.new("L", (N, N), 0)
sp = shadow.load()
for y in range(N):
    for x in range(N):
        if rounded_inside(x + 0.5 - 5 * K, y + 0.5 - 6 * K, x0, y0, x1, y1, r) >= 0:
            sp[x, y] = 70
shadow = shadow.filter(ImageFilter.GaussianBlur(3 * K))

img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
px = img.load()
for y in range(N):
    for x in range(N):
        a, col = 0, (0, 0, 0)
        d = rounded_inside(x + 0.5, y + 0.5, x0, y0, x1, y1, r)
        if d >= 0:
            if d < bev:
                # on the bevel: which side faces the light (top-left) or away (bottom-right)
                to_left, to_top = (x - x0), (y - y0)
                to_right, to_bottom = (x1 - x), (y1 - y)
                nearest = min(to_left, to_top, to_right, to_bottom)
                k = 1 - d / bev  # stronger at the outer edge
                if nearest in (to_top, to_left):
                    col, a = (255, 255, 255), int(110 * (0.5 + 0.5 * k))
                else:
                    col, a = (0, 0, 0), int(85 * (0.5 + 0.5 * k))
            else:
                col, a = (255, 255, 255), 22  # the stud's flat top, a touch lighter than the face
        else:
            a = max(a, shadow.getpixel((x, y)))
        px[x, y] = (*col, a)

out = pathlib.Path(__file__).resolve().parent / "stud.png"
img = img.resize((OUT, OUT), Image.LANCZOS)
img.save(out)
print("wrote", out)

# For meshes the picture MULTIPLIES the colour, so clear black shading would turn the whole model black. Flatten it
# onto a light grey instead: the shadows darken, the highlights lift back toward white, and each part keeps its colour.
BASE = 225
flat = Image.new("RGBA", img.size, (BASE, BASE, BASE, 255))
flat.alpha_composite(img)
mesh = out.with_name("stud_mesh.png")
flat.convert("RGB").save(mesh)
print("wrote", mesh)
