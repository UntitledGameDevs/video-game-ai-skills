---
name: concept-views
description: Draws or completes a model's concept as separate views, one view per picture on locked cameras, and checks the views agree with each other and with the user's concept. Use when a making skill reaches its concept or part-sheet step, or the user says "draw the views", "make the concept sheet", "the views don't match", "check the views agree". Not for building the model; that is the calling skill.
---

# Concept views

A concept is a promise; the views are the blueprint the build is held to. Every view is its own picture, on the same
locked cameras the build will later be filmed on, so a drawing and a render can be laid one over the other.

## Takes (from the calling skill)
- The concept: the user's drawing or video, or the chosen idea when there is no drawing.
- The calling skill's look rules (what a finished model of this kind looks like) and its pose rules.
- What to draw: the whole model only, or the whole model and then every part alone.
- The model's size, and for part sheets each part's proportions.

## Gives back
- `views/<view>.png` for front, back, left and right, and a three-quarter for reference; for part sheets,
  `parts/<Part>/<view>.png` the same way.
- `palette.json`: every colour named, with its hex sampled from that part of the concept, and which parts glow.
- `sheet-read.md`: the scale, every landmark's height and width with the picture it came from, the posture, and the
  parts list big to small.
- The scores, and every spot that was set aside, written with its reason.

## Rules that always hold
- **One view per picture** [prose]: every view is its own picture, each later view given the finished ones as its
  guide. A whole sheet asked for on one page comes out with each view a slightly different model. The side view is
  drawn first for long bodies, and every other view is checked against it.
- **Draw it like a finished 3D model** [prose; the calling skill's look]: clear light (a key light, soft fill, a
  shadow on the ground), a plain floor and backdrop, no text, nothing else in the frame (no base, clouds or props:
  those are separate models).
- **A simple neutral pose** [prose]: the body straight and level, limbs clearly spaced, symmetrical, no coils,
  twists or crossings, so every view is the same model turned on a turntable. Never stiff: keep the natural line.
  Dramatic poses come from the rig, never from the concept.
- **The same locked cameras on every sheet** [enforced by `sheet_cameras.py`]: orthographic, Blender +Z up, the
  model facing -Y: front 0, left three-quarter 45 (reference), left profile 90, back 180, right profile 270, pitch
  and roll 0, one pivot and span per subject for the whole run.
- **Scores use four sides only: front, back, left and right** [prose; the tools take the four views]. The
  three-quarter is drawn for the eye and never scored: a square block turned 45 degrees can never match a drawn
  three-quarter.
- **Score only where the concept agrees with itself** [enforced by `concept_match.py --mirror`]. A concept's own
  views disagree in places. A drawing is scored only where they agree; the rest is set aside and written down, never
  chased.
- **The user's reference may disagree; the skill's own pictures may not** [enforced by `sheet_agreement.py`]. Where
  the concept's views disagree, the builder works out the most likely 3D shape itself (the clearest view and the
  features the model is known by win) and writes the choice and why. Where the concept leaves something out (a
  hidden back), the builder designs it in the concept's style and marks it "inferred". Every picture the skill
  draws must agree with the others; a view that fails is drawn again with the agreeing views as its guide, never
  averaged in the build. The front wins a tie.
- **A hex for every material** [prose]: sampled from that part's own lit area in the concept (the median of its
  pixels), never a nearby colour of another material and never a named colour from memory, and written into every
  prompt for that part.
- **A picture reserve** [prose]: at most 3 drawings a view, then the closest is kept, marked open with its numbers,
  and the run goes on. Hold back part of the picture allowance for redraws a later step sends back. One open view
  never blocks the rest.

## Steps
Copy this checklist and tick it as you go. `<skill>` is this skill's folder. The builder runs these steps; you
relay and re-run the checks.

1. **The whole model, four views.** When there is no drawing: the front first (the side first for long bodies),
   then the other profiles, the back and a three-quarter for the eye, each its own picture made with the finished
   views attached as its guide, on the locked cameras: orthographic, same scale and light, plain background. When
   there is a drawing: only the missing views, the same way. From a video, pull the clearest frame at each angle
   (`ffmpeg -ss <t> -i <video> -frames:v 1 <out.png>`). A picture the image tool refuses is reworded, never resent
   as it was. Piece the views together for showing with `python <skill>/scripts/sheet_join.py`.
   Check: four views and a three-quarter, each one picture, on the same framing; every view is marked supplied
   (from the concept) or drawn (made by the skill).

2. **Do the views agree?** Run one of the two checks, as the calling skill says:
   - the full check: `python <skill>/scripts/sheet_agreement.py <out.json> front=<png> side=<png> back=<png>`
     (front against back flipped at least 90%, one 3D shape carved from every outline explaining each view at least
     90%, shared widths and depths within 5%);
   - the outline check, for a creature with no part sheets:
     `python <skill>/scripts/views_agree.py --front front.png --back back.png --left left.png --right right.png --out <folder>`
     (front against the mirrored back, left against the mirrored right; 0.85 overlap by default, a starting point).
   Check: PASS, and every feature seen in two views is the same in both; or the rows that differ are written down
   and judged by eye. A failing view is drawn again, up to the reserve.

3. **The parts (only when the calling skill asks for part sheets).** For each part in the caller's list: front,
   left profile, back and right profile of that part alone, in its assembled pose (a three-quarter for the eye),
   plus the top, underside or joint face where it explains the shape. One view per picture, at the caller's
   proportions and in its look, with the whole views as the guide, on the locked cameras. A piece that wraps
   another (hair on a head) is drawn on its blank base, so every view is one solid outline.
   Check: `sheet_agreement.py` PASSES for each part's views (with `top=` where drawn) and they tell one 3D story:
   every gap, opening or lock seen in one view is where the others say it is.
   `python <skill>/scripts/concept_match.py <concept view> <part box> <sheet view> --mirror <the concept's opposite view> <its part box> --part-color <R,G,B> --out <part>/<view>-match.png`
   PASSES for each scored view against the concept's own crop at that angle
   ([concept match](references/concept-match.md)); a view it sets aside is written with the reason it printed.
   Each view is judged by eye beside the crop: the same forms, the same count, the same colour, the same
   silhouette.

4. **Read the sheet.** Write `sheet-read.md`. Ignore titles, labels and backdrop. From the FRONT view pick a scale
   (pixels per unit at the agreed size) and write the height of every landmark (feet, knees, hips, waist, chest,
   shoulders, chin, eyes, head top, horn or ear tips) and the width of each mass; from the SIDE view the depth. The
   posture. The parts list with counts, big to small. Where the views disagree: the front wins for width and
   height, the side for depth. Then the heights at that shared scale:
   `python <skill>/scripts/sheet_agreement.py --heights front=<png>@<centre y>,<px per unit> side=... back=...`
   (every view's top and bottom within 5% of the piece's height: turning cannot change a height).
   `palette.json`: one hex per colour, sampled as the rule says, and which parts glow.
   [Reading a drawing for sculpture](references/picture-dissection.md) helps for each feature the model is known
   by, and when a likeness is off and the numbers cannot say why.
   Check: every landmark has its number and the picture it came from; every sheet's heights PASS; every colour has
   its hex and its place.

5. **Show it.** The views side by side, labelled, and each part's sheets, into the run's `show/`; the front shrunk
   to thumbnail size beside them.
   Check: the front reads as what it is at thumbnail size; the user has seen them, and approved them when the
   calling skill requires it before a build.

## Done means
- Four views and a three-quarter, one picture each, on the locked cameras; part sheets when asked.
- The views agree, or each difference is written with its reason; every scored view passes or is open with its
  numbers.
- `sheet-read.md` and `palette.json` are complete; the user has seen the views.

Report lines for the calling skill's report:
```
Views: <n> views, <n> part sheets; agreement <pass / rows that differ>; four-side scores pass <k> of <n>; set aside: <part/view: why>
Palette: <n> colours (<k> glow); scale <px per unit>; size <height>
```

## Gotchas
- **A crowded sheet disagrees with itself.** A concept drawn with every angle on one page came out as a slightly
  different model in every view. One view per picture, each guided by the first.
- **A dramatic pose breaks the views.** A coiled pose differed in every view, so no view could be measured against
  another. A simple neutral pose, side view first for long bodies; the pose comes from the rig.
- **Scores chased contradictions.** A three-quarter drawing could never match a block turned 45 degrees, and the
  concept's own views disagreed in places. Four sides only, and only where the concept agrees with itself.
- **A sheet can pass every scale-free check and still be wrong.** One view passed with its crown sitting low; the
  heights check at the shared scale (step 4) catches it.
- **A wrong colour is a missing hex.** A hat came out the trim's colour because the brief listed "4 to 6 colours"
  and none was the hat's. A hex for every material, sampled from that part, in every prompt.
- **A picture reserve keeps a run alive.** A run spent its whole allowance on first drawings, so a bad view could
  not be redrawn later. Hold some back.

## Example
A creature from an idea, no part sheets. The side view is drawn first, then front, back, the other side and a
three-quarter, each guided by the first. Then:
```
python <skill>/scripts/views_agree.py --front front.png --back back.png --left left.png --right right.png --out show/02-concept/agree
```
Both pairs reach the bar. `sheet-read.md` gives the landmark heights and a parts list of 126 parts, big to small;
`palette.json` holds 24 colours, one glowing. The user approves the views and the build starts. The report lines:
```
Views: 5 views, 0 part sheets; agreement pass; four-side scores not run (no part sheets); set aside: none
Palette: 24 colours (1 glow); scale 96 px per stud; size 5 studs
```

## Limits and hand-offs
- What the model looks like and how it is posed: the calling skill's rules.
- `views_agree.py` compares outlines only; a dark ground shadow or a label touching the model counts as body.
- The bars are starting points. Change them for your style and say so in the report.
- The image tool is the builder's own. None ships here.
