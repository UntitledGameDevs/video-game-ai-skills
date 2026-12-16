# Clay muscles: building a carved block from a muscle list

The list format and the two commands for the clay tool. How many masses, how deep and when to stop is in
[details](details.md), part 2.

A carved block's muscles are a list you can read, not a formula. `scripts/clay_muscles.py` sinks each listed muscle
into the block as a real rounded shape (an ellipsoid) and merges everything like clay (a voxel remesh, then a light
smooth, then a cut to the triangle budget), so each muscle is round and a crisp crease forms wherever two meet, as in
the drawings. Height formulas (sums of soft bumps) were tried first and came out flat faces with scratchy grooves.

## The list: `parts/<Part>/muscles.json`
```json
{
  "part": "UpperArm",
  "size": [1.0, 1.0, 1.63],
  "contacts": ["-X:0-0.35"],
  "bevel": 0.06,
  "tris": 3500,
  "skin": [0.92, 0.36, 0.13],
  "faces": {
    "front": [
      {"name": "shoulder dome", "u": -0.10, "v": 0.24, "w": 0.80, "h": 0.30, "turn": -8, "height": 0.13},
      {"name": "biceps", "u": -0.22, "v": 0.66, "w": 0.60, "h": 0.26, "turn": 0, "height": 0.13}
    ],
    "side": [], "back": [], "inner": []
  }
}
```
- `size` from `sizes.json` (width X, depth Y, height Z, studs); the LEFT limb; the right is its mirror (step 5).
- `contacts`: the part map's contact patches, kept flat (a side face and the span of the height from the top).
  The joint ends (top and bottom) are always flat.
- `skin`: linear RGB of the brief's sampled skin hex (convert from sRGB; Blender's colour picker shows both).
- Faces: `front` (-Y), `back` (+Y), `side` (the outer face the left profile shows, +X for a left limb), `inner`.
- Each muscle as that face's DRAWING shows it: `u` from -1 (picture left) to +1 (picture right), `v` from 0 (top) to
  1 (bottom); `w`, `h` its half-width and half-height in those units (`w` 0.5 spans half the face); `turn` tilts it
  clockwise as seen, in degrees; `height` how far it stands out, in block widths. Optional `sink` (studs, default
  0.06): deeper makes a flatter, wider-based mass.
- The tool keeps the full-detail build as `<Part>_high` in the same file (hidden in renders), so a bake step can use
  it later. Its cut to `tris` is a plain decimate, a stopgap, not an optimizer. It keeps the joint ends flat, reports
  a muscle that runs past the face's side edge (it would bulge round the corner and the outline stops being a box),
  and writes `build.json` (triangles, warnings).

## Build and compare
- Build (inside Blender, absolute paths):
  `blender --background --factory-startup --python-exit-code 1 --python scripts/clay_muscles.py -- <abs>/parts/<Part>/muscles.json <abs>/parts/<Part>/clay<NN>`
  It writes `clay-front.png`, `clay-side.png`, `clay-back.png`, `clay-right.png` and `clay-quarter.png` (reference).
  Leave out the top-level `"blend"` (the blended build melted masses together).
- Compare: `python scripts/clay_compare.py <the part's sheet folder> parts/<Part>/clay<NN> parts/<Part>/clay<NN>/compare.png`:
  the drawing above, the clay below, form_match numbers under each. The sheet folder holds `front.png`, `side.png`,
  `back.png` and `right.png` (or `inner.png`).
