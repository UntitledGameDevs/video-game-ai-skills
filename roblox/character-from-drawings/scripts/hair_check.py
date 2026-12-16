"""Hair checks: is the drawn hair the right hair, and does the model cover the drawn hair.

    python hair_check.py like  <view>=<sheet.png>@<cy>,<ppu> ... --ref <view>=<reference.png>@<cy>,<ppu> ... [options]
    python hair_check.py model <view>=<sheet.png>@<cy>,<ppu>,<masks.png> ... [options]
    python hair_check.py --self-test
    blender --background --factory-startup --python-exit-code 1 --python hair_check.py -- <the same arguments>
      (Blender's own Python has numpy only: the tool then reads and writes pictures through Blender)

Pictures are hair drawn on the blank head on a plain background: the hair sheet, or the reference (the concept's hair
cut out onto a plain background, or the best earlier accepted hair sheet). <cy>,<ppu> place each picture's head: the
head-centre row and pixels per stud (or per head unit) from the sheet's height check. The head's column is the middle
of the visible skin at the chin; a back view whose chin is hidden may give it as <cy>,<ppu>,<cx> (like only).
Masks are hair_masks.py renders: hair pure red, head pure green, background black, with head.json beside them.

like: the reference is laid on the sheet in studs, then per view
  outline       hair-only overlap of the two (intersection over union), the head not counted
  head covered  the share of the head's box the hair covers, in the sheet and in the reference
model: the sheet is laid on the render in studs, then per view
  outline  hair-only overlap of drawn hair and model hair
  covered  the share of the drawn hair the model's hair covers
  scalp    the share of the drawn hair where the model shows bare head (see-through, bald patches)
  extra    the share of the model's hair outside the drawn hair

The bars are printed with every result (BARS below, one place): a number points, the user's eye decides.
Used by character-from-drawings step 9b (references/details.md, the hair part).

Options:
  --out <folder>          where overlays and result.json go (default: no overlays, result.json not written)
  --skin R,G,B            the skin colour from the hair card (default: orange skin, red well above blue)
  --head <w>,<h>          the head's width and height in studs or units (default 1.25,1.25, a Roblox head)
  --allow-missing <view>  a sheet view with no reference that may be skipped (like); repeat for more
Exit codes: 0 PASS, 1 FAIL, 2 bad input (nothing to compare, a picture with no head, a missing file).
"""
import hashlib
import json
import os
import sys

import numpy as np

BARS = {
    "like": {"outline_min": 0.75, "head_covered_diff_max": 0.10},
    "model": {"outline_min": 0.70, "covered_min": 0.75, "scalp_max": 0.06},
}


class BadInput(Exception):
    pass


# ---- small image helpers; SciPy and Pillow when present, numpy otherwise (Blender's Python has numpy only) ----
try:
    from scipy import ndimage as _nd
except Exception:  # noqa: BLE001
    _nd = None


# The three-quarter view is printed as a hint and never counted in PASS: only four sides are scored (front, back,
# left, right); a three-quarter view is a reference for the eye.
HINT_ONLY = {"quarter"}

def _shift_or(m, it):
    out = m.copy()
    for _ in range(it):
        o = out.copy()
        o[1:] |= out[:-1]; o[:-1] |= out[1:]; o[:, 1:] |= out[:, :-1]; o[:, :-1] |= out[:, 1:]
        out = o
    return out


def dilate(m, it):
    return _nd.binary_dilation(m, iterations=it) if _nd else _shift_or(m, it)


def erode(m, it):
    return _nd.binary_erosion(m, iterations=it) if _nd else ~_shift_or(~m, it)


def opening(m, it):
    return dilate(erode(m, it), it)


def fill_holes(m):
    """Fill the holes inside a shape (a face's eyes and mouth inside its skin)."""
    if _nd:
        return _nd.binary_fill_holes(m)
    outside = np.zeros(m.shape, bool)
    outside[0, :] = ~m[0, :]; outside[-1, :] = ~m[-1, :]; outside[:, 0] = ~m[:, 0]; outside[:, -1] = ~m[:, -1]
    while True:
        grown = dilate(outside, 1) & ~m
        if (grown == outside).all():
            return ~outside
        outside = grown


def biggest(m):
    """The biggest connected piece (4-neighbour)."""
    if not m.any():
        return m
    if _nd:
        lab, n = _nd.label(m)
        return lab == 1 + int(np.argmax(_nd.sum(m, lab, range(1, n + 1))))
    lab = np.zeros(m.shape, np.int32)
    best, best_n, cur = 0, 0, 0
    for y, x in zip(*np.nonzero(m)):
        if lab[y, x]:
            continue
        cur += 1
        stack, n = [(y, x)], 0
        lab[y, x] = cur
        while stack:
            a, b = stack.pop()
            n += 1
            for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= c < m.shape[0] and 0 <= d < m.shape[1] and m[c, d] and not lab[c, d]:
                    lab[c, d] = cur
                    stack.append((c, d))
        if n > best_n:
            best, best_n = cur, n
    return lab == best


def load(path):
    if not os.path.isfile(path):
        raise BadInput(f"no such picture: {path}")
    try:
        from PIL import Image
        return np.asarray(Image.open(path).convert("RGB")).astype(np.int16)
    except ImportError:
        import bpy  # inside Blender
        im = bpy.data.images.load(path)
        w, h = im.size
        a = np.array(im.pixels[:], np.float32).reshape(h, w, im.channels)[::-1, :, :3]
        return (a * 255).round().astype(np.int16)


def save(path, rgb):
    try:
        from PIL import Image
        Image.fromarray(rgb).save(path)
    except ImportError:
        import bpy
        h, w, _ = rgb.shape
        im = bpy.data.images.new(os.path.basename(path), w, h)
        px = np.concatenate([rgb[::-1].astype(np.float32) / 255, np.ones((h, w, 1), np.float32)], 2)
        im.pixels[:] = px.ravel()
        im.filepath_raw = path
        im.file_format = "PNG"
        im.save()


# ---- finding hair and head ----
def drawing_masks(a, skin_rgb=None):
    """Hair and skin in a drawing on a plain background."""
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = np.median(border, axis=0)
    fg = opening(np.abs(a - bg).sum(axis=2) > 45, 1)
    if skin_rgb is None:
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        skin = fg & (r - b > 55) & (r > 140) & (r >= g)
    else:
        skin = fg & (np.abs(a - np.array(skin_rgb)).sum(axis=2) < 70)
    skin = fill_holes(biggest(opening(skin, 2)))     # the face's eyes, mouth and cheeks are holes in the skin, not hair
    hair = fg & ~dilate(skin, 2)
    return hair, skin


def render_masks(a):
    r, g, _ = a[..., 0], a[..., 1], a[..., 2]
    return (r > 128) & (g < 100), (g > 128) & (r < 100)


def parse_place(text, what):
    try:
        nums = [float(x) for x in text.split(",")]
    except ValueError:
        raise BadInput(f"{what}: '@{text}' must be <cy>,<ppu>[,<cx>]")
    if len(nums) not in (2, 3) or nums[1] <= 0:
        raise BadInput(f"{what}: '@{text}' must be <cy>,<ppu>[,<cx>] with ppu above 0")
    return nums


def head_column(skin, cy, ppu, head_h, what):
    if not skin.any():
        raise BadInput(f"{what}: no skin found; give the skin colour (--skin) or the column (@cy,ppu,cx)")
    rows = np.flatnonzero(skin.any(axis=1))
    band = skin[max(rows.min(), rows.max() - int(0.08 * head_h * ppu)):rows.max() + 1]
    cols = np.flatnonzero(band.any(axis=0))
    return (cols.min() + cols.max()) / 2


def sample(mask, fy, fx):
    inside = (fy >= 0) & (fy < mask.shape[0]) & (fx >= 0) & (fx < mask.shape[1])
    return mask[np.clip(fy.round().astype(int), 0, mask.shape[0] - 1),
                np.clip(fx.round().astype(int), 0, mask.shape[1] - 1)] & inside


def digest(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


# ---- the two checks ----
def split_views(args, what):
    out = {}
    for a in args:
        if "=" not in a:
            raise BadInput(f"{what}: '{a}' must be <view>=<picture>@<cy>,<ppu>...")
        v, p = a.split("=", 1)
        out[v] = p
    return out


def cmd_like(argv, opt):
    if "--ref" not in argv:
        raise BadInput("like: needs --ref with a reference for each view")
    i = argv.index("--ref")
    got, want = split_views(argv[:i], "sheet"), split_views(argv[i + 1:], "reference")
    if not got:
        raise BadInput("like: no sheet views given")
    bars = BARS["like"]
    rows, ok = [], True
    print(f"bars: outline at least {bars['outline_min']}, head covered within {bars['head_covered_diff_max']} of the reference")
    print(f"{'view':8} {'outline':>8} {'head covered':>13} {'reference':>10}")
    hw, hh = opt["head"]
    for v, spec in got.items():
        if v not in want:
            if v in opt["allow"]:
                print(f"{v:8} skipped (no reference, allowed)")
                continue
            print(f"{v:8} FAIL: no reference for this view (give one, or --allow-missing {v})")
            ok = False
            rows.append(dict(view=v, verdict="FAIL", reason="no reference"))
            continue
        sp, sreg = (spec.split("@", 1) + [None])[:2]
        rp, rreg = (want[v].split("@", 1) + [None])[:2]
        if not sreg or not rreg:
            raise BadInput(f"{v}: both pictures need @<cy>,<ppu> (from the height check)")
        s, r = parse_place(sreg, sp), parse_place(rreg, rp)
        hair, skin = drawing_masks(load(sp), opt["skin"])
        rhair, rskin = drawing_masks(load(rp), opt["skin"])
        scx = s[2] if len(s) == 3 else head_column(skin, s[0], s[1], hh, sp)
        rcx = r[2] if len(r) == 3 else head_column(rskin, r[0], r[1], hh, rp)
        H, W = hair.shape
        yy, xx = np.mgrid[0:H, 0:W]
        u, w = (xx - scx) / s[1], (s[0] - yy) / s[1]          # studs from the head centre
        rh = sample(rhair, r[0] - w * r[1], rcx + u * r[1])
        iou = (hair & rh).sum() / max(1, (hair | rh).sum())
        box = (np.abs(u) <= hw / 2) & (np.abs(w) <= hh / 2)
        cover, rcover = (hair & box).sum() / box.sum(), (rh & box).sum() / box.sum()
        good = iou >= bars["outline_min"] and abs(cover - rcover) <= bars["head_covered_diff_max"]
        ok &= good or v in HINT_ONLY
        print(f"{v:8} {iou:8.3f} {cover:13.2f} {rcover:10.2f}  {('hint, ' if v in HINT_ONLY else '') + ('pass' if good else 'FAIL')}")
        rows.append(dict(view=v, outline=round(float(iou), 4), head_covered=round(float(cover), 4),
                         reference_head_covered=round(float(rcover), 4), verdict="pass" if good else "FAIL",
                         sheet=sp, sheet_sha=digest(sp), reference=rp, reference_sha=digest(rp)))
        if opt["out"]:
            over = np.zeros((H, W, 3), np.uint8)
            over[hair & rh] = (90, 90, 90)
            over[hair & ~rh] = (60, 110, 230)   # in the sheet, not in the reference
            over[rh & ~hair] = (230, 60, 60)    # in the reference, missing from the sheet
            save(os.path.join(opt["out"], f"like-{v}.png"), over)
    if not rows:
        raise BadInput("like: nothing was compared")
    return ok, rows, bars


def cmd_model(argv, opt):
    views = split_views(argv, "model")
    if not views:
        raise BadInput("model: no views given")
    bars = BARS["model"]
    rows, ok = [], True
    print(f"bars: outline at least {bars['outline_min']}, covered at least {bars['covered_min']}, scalp at most {bars['scalp_max']}")
    print(f"{'view':8} {'outline':>8} {'covered':>8} {'scalp':>6} {'extra':>6}")
    for v, spec in views.items():
        if "@" not in spec:
            raise BadInput(f"{v}: '{spec}' must be <sheet.png>@<cy>,<ppu>,<masks.png>")
        dpath, rest = spec.split("@", 1)
        reg, mpath = rest.rsplit(",", 1)
        cy, dppu = parse_place(reg, dpath)[:2]
        hj = os.path.join(os.path.dirname(mpath), "head.json")
        if not os.path.isfile(hj):
            raise BadInput(f"{v}: no head.json beside {mpath} (made by hair_masks.py)")
        head = json.load(open(hj))
        dhair, dskin = drawing_masks(load(dpath), opt["skin"])
        mhair, mhead = render_masks(load(mpath))
        if not mhead.any() and not mhair.any():
            raise BadInput(f"{v}: {mpath} has no red hair or green head")
        H, W = mhair.shape
        mppu = W / head["span"]
        cx = head_column(dskin, cy, dppu, head["height"], dpath)
        yy, xx = np.mgrid[0:H, 0:W]
        u, w = (xx - (W - 1) / 2) / mppu, ((H - 1) / 2 - yy) / mppu
        d = sample(dhair, cy - w * dppu, cx + u * dppu)
        inter = (d & mhair).sum()
        outline = inter / max(1, (d | mhair).sum())
        covered = inter / max(1, d.sum())
        scalp = (d & mhead & ~mhair).sum() / max(1, d.sum())
        extra = (mhair & ~d).sum() / max(1, mhair.sum())
        good = outline >= bars["outline_min"] and covered >= bars["covered_min"] and scalp <= bars["scalp_max"]
        ok &= good or v in HINT_ONLY
        print(f"{v:8} {outline:8.3f} {covered:8.3f} {scalp:6.3f} {extra:6.3f}  {('hint, ' if v in HINT_ONLY else '') + ('pass' if good else 'FAIL')}")
        rows.append(dict(view=v, outline=round(float(outline), 4), covered=round(float(covered), 4),
                         scalp=round(float(scalp), 4), extra=round(float(extra), 4), verdict="pass" if good else "FAIL",
                         sheet=dpath, sheet_sha=digest(dpath), masks=mpath, masks_sha=digest(mpath)))
        if opt["out"]:
            over = np.zeros((H, W, 3), np.uint8)
            over[d & mhair] = (90, 90, 90)
            over[d & ~mhair] = (230, 60, 60)           # drawn, not built
            over[mhair & ~d] = (60, 110, 230)          # built, not drawn
            over[d & mhead & ~mhair] = (250, 220, 40)  # drawn hair, bare head showing
            save(os.path.join(opt["out"], f"model-{v}.png"), over)
    return ok, rows, bars


# ---- self-test: a drawn hair, a model that covers it, and one that misses it ----
def self_test():
    import tempfile
    d = tempfile.mkdtemp(prefix="hair_check_")
    H = W = 400
    yy, xx = np.mgrid[0:H, 0:W]

    def drawing(hair_rows):
        a = np.full((H, W, 3), (110, 135, 165), np.uint8)
        head = (np.abs(xx - 200) <= 100) & (np.abs(yy - 250) <= 100)
        a[head] = (240, 170, 110)
        for ex in (160, 240):
            a[(np.abs(xx - ex) <= 14) & (np.abs(yy - 280) <= 14)] = (30, 30, 30)     # eyes
        a[(np.abs(xx - 200) <= 40) & (np.abs(yy - 320) <= 10)] = (250, 250, 250)    # mouth
        hair = (np.abs(xx - 200) <= 130) & (yy >= 120) & (yy <= hair_rows)
        a[hair & ~((yy > 180) & (np.abs(xx - 200) < 90))] = (225, 225, 245)
        return a

    good = drawing(200)
    save(os.path.join(d, "sheet.png"), good)
    save(os.path.join(d, "ref.png"), good)
    save(os.path.join(d, "bad.png"), drawing(140))
    # renders: same scale (ppu 160 px per stud, head 1.25 wide = 200 px), centre (199.5, 199.5) vs drawing head at 250
    for name, rows in (("good", 200), ("bad", 140)):
        os.makedirs(os.path.join(d, name), exist_ok=True)
        m = np.zeros((H, W, 3), np.uint8)
        head = (np.abs(xx - 199.5) <= 100) & (np.abs(yy - 199.5) <= 100)
        m[head] = (0, 255, 0)
        hair = (np.abs(xx - 199.5) <= 130) & (yy >= 70) & (yy <= rows - 50)
        m[hair & ~((yy > 130) & (np.abs(xx - 199.5) < 90))] = (255, 0, 0)
        save(os.path.join(d, name, "front.png"), m)
        json.dump(dict(width=1.25, height=1.25, span=W / 160), open(os.path.join(d, name, "head.json"), "w"))
    opt = dict(out=None, skin=None, head=(1.25, 1.25), allow=set())
    reg = "@250,160"
    checks = [
        ("like, same drawing passes", cmd_like([f"front={d}/sheet.png{reg}", "--ref", f"front={d}/ref.png{reg}"], opt)[0], True),
        ("like, short hair fails", cmd_like([f"front={d}/bad.png{reg}", "--ref", f"front={d}/ref.png{reg}"], opt)[0], False),
        ("like, missing reference fails", cmd_like([f"front={d}/sheet.png{reg}", f"back={d}/sheet.png{reg}", "--ref", f"front={d}/ref.png{reg}"], opt)[0], False),
        ("model, covering model passes", cmd_model([f"front={d}/sheet.png{reg},{d}/good/front.png"], opt)[0], True),
        ("model, short model fails", cmd_model([f"front={d}/sheet.png{reg},{d}/bad/front.png"], opt)[0], False),
    ]
    bad_input = 0
    for argv, fn in ((["--ref"], cmd_like), ([], cmd_model), ([f"front={d}/none.png@1,1", "--ref", f"front={d}/none.png@1,1"], cmd_like)):
        try:
            fn(argv, opt)
        except BadInput:
            bad_input += 1
    checks.append(("empty or missing input is refused", bad_input == 3, True))
    fh, _ = drawing_masks(load(os.path.join(d, "sheet.png")))
    checks.append(("a face's eyes and mouth are not hair", not fh[260:340, 140:260].any(), True))
    print("\nself-test (scipy" + (" present" if _nd else " absent, numpy fallback") + "):")
    all_ok = True
    for name, got, want in checks:
        right = got == want
        all_ok &= right
        print(f"  {'ok ' if right else 'BAD'} {name}")
    print("SELF-TEST", "PASS" if all_ok else "FAIL")
    return all_ok


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    if argv[0] == "--self-test":
        return 0 if self_test() else 1
    cmd, rest = argv[0], argv[1:]
    opt = dict(out=None, skin=None, head=(1.25, 1.25), allow=set())
    args = []
    i = 0
    while i < len(rest):
        a = rest[i]
        if a in ("--out", "--skin", "--head", "--allow-missing"):
            if i + 1 >= len(rest):
                raise BadInput(f"{a} needs a value")
            val = rest[i + 1]
            if a == "--out":
                os.makedirs(val, exist_ok=True)
                opt["out"] = val
            elif a == "--skin":
                opt["skin"] = [int(x) for x in val.split(",")]
            elif a == "--head":
                opt["head"] = tuple(float(x) for x in val.split(","))
            else:
                opt["allow"].add(val)
            i += 2
        else:
            args.append(a)
            i += 1
    if cmd not in ("like", "model"):
        raise BadInput(f"unknown mode '{cmd}': like, model or --self-test")
    ok, rows, bars = (cmd_like if cmd == "like" else cmd_model)(args, opt)
    verdict = "PASS" if ok else "FAIL"
    print(("LIKENESS " if cmd == "like" else "MODEL ") + verdict)
    if opt["out"]:
        json.dump(dict(check=cmd, bars=bars, views=rows, verdict=verdict),
                  open(os.path.join(opt["out"], f"result-{cmd}.json"), "w"), indent=1)
    return 0 if ok else 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]))
    except BadInput as e:
        print("BAD INPUT:", e)
        sys.exit(2)
