# Concept match: holding part drawings to the concept (concept-views, step 3)

The rule: the part drawings are scored against the concept, and the score is set aside only where two concept views
differ or the concept cannot show the part. Everywhere else the score is relied on.

## What `scripts/concept_match.py` measures
Each part view against the same part cut from the concept's whole view at that angle, both masked (the concept by
the part's own colour, so cloth, trim and neighbours drop out) and cropped to their outline:
- **ratio**: height over width against the true Roblox block (`--rig W,H`), so a drawing can't come out taller than
  the part. Bar 0.90 to 1.10. Checked even where the concept hides the part.
- **outline**: each free edge's waves per twentieth of the height, against the concept's, in part widths. Bar 0.035.
  An edge named `--flat` is a contact face and is checked for straightness instead (bar 0.02).
- **forms**: the big muscle masses: the shading's coarse band (5% to 20% of the width) correlated inside both
  outlines, at the best fit within the image tool's wobble (stretch 0.85 to 1.15, slide 5%). Bar 0.60. Both
  pictures are drawings from the same artist and light, so here, unlike a clay render, shading can be compared.

Always give `--part-color R,G,B` (the brief's sampled hex for this part). Without it the tool falls back to a warm
light skin test that only fits light warm skin: any other character's parts read as hidden and go unscored.

## When it is set aside (always printed, with the reason)
- **hidden**: over 40% of the part's box does not show the part's colour in the concept (cloth over it), or with
  `--shows top|bottom` the concept shows under 35% of the part's height.
- **disagree**: with `--mirror`, the edge twentieths where the concept's front and flipped back (or left and right)
  differ by more than the outline bar are left out; over half differing, the outline is set aside for that view.

Run, for each scored view (front with back, left with right):
`python scripts/concept_match.py <concept view> <part box> <sheet view> --mirror <the concept's opposite view> <its part box> --part-color <R,G,B> --out <part>/<view>-match.png`
Leave `--mirror` out only when the concept has no opposite view, and write so. A view that fails is drawn again, at
most 3 drawings a view; then the best-scoring one is kept, marked open with its numbers, and the run goes on.

## Calibration (one character)
| Pair | forms | verdict |
|---|---|---|
| upper arm against itself upside down (wrong) | 0.42 | FAIL |
| shin against upper arm (wrong part) | 0.51 | FAIL |
| arm redraws the user steered, front / side / back | 0.89 / 0.64 / 0.65 | PASS |
| a four-limb sheet drawn from the concept (the user: not good enough) | upper arm 0.41 to 0.77; every block 1.24 to 1.76 too tall | FAIL |
| parts redrawn from a crop | upper arm 0.52 to 0.85, shins -0.23 to 0.03; all 1.07 to 1.52 too tall | FAIL |
| parts cut from the concept, the image tool cleaning edges and filling only the hidden share | 0.86 to 0.99; ratio 0.94 to 1.02 | PASS |

The bar sits between the wrong pairs (at most 0.51) and the redraws the user steered (at least 0.64). Firm it
up on your own characters, and trust your eye where they differ.
