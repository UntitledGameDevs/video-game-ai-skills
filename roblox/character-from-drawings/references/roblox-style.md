# Turning any reference into the Roblox style, in 3D

A reference can be anything: an anime drawing, a game render, a photo of real armour, a sketch. The skill keeps its
DESIGN (which pieces, where they sit, their colours, the features the character is recognised by) and re-makes its
FORMS in Roblox's language: big clear 3D shapes on blocks, chunky enough to read at play size, with the small things
painted. Translate, never trace. This page is how, the same for every piece: the body (with
[body styles](body-styles.md)), armour, clothes, hair, accessories, props the character holds.

## The house look: enhanced blockiness
Still Roblox blocky, still 3D, but never perfectly blocky and never perfectly 3D. The build must come out looking
like the character's own concept in that look:
- **The body:** each block's square ends and joints kept with small rounded edges, and where the concept shows
  muscles, big full muscles CARVED AND PADDED: crisp valleys cut into the block between them, and each muscle a full
  pad built out on top of the block, standing proud of the box so it shows in the silhouette from every side. The
  face is a flat print.
- **The clothes and the detail:** clothes are 3D shells clearly bigger than the plain blocks under them, a few big
  folds and ruffles sculpted and the rest painted, trims as one chunky form, layers as clear steps, every small thing
  painted, all shaded like an illustration.

In numbers: on bare blocks, corners round 0.05 to 0.12 and the sides swelling 0.04 to 0.10 with the muscles in every
view (`body_style.py`); carved forms that match the drawing in clay (`form_match.py`); every attached piece at the
concept's size and place (`place_check.py`); the tiers below for every feature.

## 1. Sort every feature into one of three tiers, by its size
Measure each feature on the concept at Roblox scale (the frame's sizes, `sizes.json`), against w, the width of the
block it sits on (an upper arm, a thigh, the torso's front). Write the tier of every feature in the piece's entry in
`inventory.json` (`forms: [{name, size_w, tier, why}]`).

| Tier | Size | Becomes | Examples |
|---|---|---|---|
| Shape | 0.15 w and over | real geometry: changes the outline, stands off the body, has visible thickness | a pauldron, a hood, a cape, a big collar, a skirt, a backpack, a sword, a hair mass, a big cuff |
| Relief | 0.04 to 0.15 w | geometry on the surface: a raised plate, a groove, a fold, a strap, a bevelled edge; at most 0.08 w deep or proud | armour plate edges, straps and belts, buttons, folds, panel lines, lapels |
| Paint | under 0.04 w | paint only, never geometry | stitches, rivets under the size, scratches, small patterns, weave, embroidery, fine strands |

A feature the character is recognised by may go up one tier and grow up to 25% so it still reads (for example a
helmet: its small rivets are paint, its band relief, its crest shape). Never down a tier to save work.

## 2. Simplify
- **Big forms first, few of them.** A piece is 1 to 3 big shapes before any relief. If the reference has eight
  overlapping armour plates on a shoulder, the Roblox piece has three, bigger.
- **Repeats are evened and counted down.** A repeated element (plates, rivets, buttons, lacing holes, belt loops,
  curls, fur clumps) keeps its count if it is 6 or fewer on a face, else drops to 4 to 6, evenly spaced and the same
  size; never one-off random detail.
- **Exaggerate the readable.** Thickness, overhangs and the gap between layers are pushed so they show at play size:
  cloth and armour at least 0.03 w thick at every edge seen; a layer that overlaps another stands at least 0.02 w
  proud of it.
- **Hard or soft, never mush.** Each material has one edge language (below); no piece is half sharp, half melted.

## 3. Each material's language
Each material row has its picture in `body-styles/` (the same framing as the body-style pictures: a plain grey arm
and leg wearing it). The picture is the target by eye; the numbers are the bar.

| Material | Edges | Surfaces | Relief | Paint | Picture |
|---|---|---|---|---|---|
| Metal armour | crisp bevel 0.02 to 0.04 w | flat facets, plates that overlap in order | panel lines, raised plates, a few big rivets | a base, a darker recess, a bright painted edge highlight, 1 trim colour | `body-styles/G-metal-armour.png` |
| Cloth | soft, rounded, thickness shown at hems | 1 to 3 big soft folds where it bunches or hangs, nowhere else | seams as shallow grooves, hems | flat colour, folds shaded in paint, stitch lines | `body-styles/H-cloth.png` |
| Leather | medium round 0.03 to 0.05 w | firmer than cloth, few folds | straps with thickness, buckles, laces, folded cuffs | stitching, darker worn edges | `body-styles/I-leather.png` |
| Fur, feathers, hair | tapered tips | chunky clumps 0.10 to 0.25 w that all point one way | layered clumps | soft shading between clumps, never noise | `body-styles/J-fur.png` |
| Hard plastic, robot shells | like metal, softer bevel | big smooth plates | panel lines, vents, recessed joint bands | flat colours, a few decals | the Hard-surface body row |
| Gems, glass, energy | faceted, few facets | simple | none | Neon or a self-lit picture for glow | none yet: make one when first needed |

A material no row fits gets a custom row the same way as a custom body style: write its edges, surfaces, relief and
paint, draw its own target picture first, then use it like a table row.

## 4. Rules that make clothes and detail read well
- **The clothes carry the 3D; the blocks stay plain under them.** Big sleeves are puffed shells wider than the arm,
  shorts wider than the legs, a shirt stands off the torso. Shape-tier clothing is a shell around the whole block,
  clearly bigger than it (at least 0.10 w out at its widest), never a skin painted on the block.
- **A few big sculpted folds, the rest painted.** 1 to 3 sculpted folds a piece, a hem or ruffle as one strong form,
  every smaller wrinkle painted shading.
- **Small things are paint, and read fine.** Abs on a classic body, a scar, thin shoe straps, weave and stitching can
  all be painted on flat faces. Under 0.04 w stays paint even for a feature the character is known by, unless it
  vanishes in the play-size test.
- **Hand-painted shading on top of the shapes.** Every piece is painted like an illustration: soft darker folds, a
  lighter top, a thin dark rim where a flat brim or plate edge meets the sky, from the piece's own sheet.
- **Trims are one chunky form.** A fur hem, a rolled cuff or a ruffle is one continuous chunky form with a few even
  lumps on its edge, not separate hairs.
- **Layers stack with clear steps.** Wrapped and layered pieces (a sash, a belt over a tunic) show each layer as its
  own step, at least 0.02 w proud of the one below.

## 5. The play-size test
A Roblox player sees the character at about 100 to 150 pixels tall. Render the whole character at 120 pixels tall
from the front, the three-quarter and the back, beside the concept scaled the same, and check by eye: every feature
it is recognised by is still there and named; no piece reads as noise or a blur; each piece's outline is a clear
shape. A feature lost at play size goes up a tier or grows (section 1); detail that turns to noise goes down to paint.

## Checks this page asks for (steps 4, 6, 9 and 12)
- Every form in `inventory.json` has its tier, and the sheets draw it at that tier (shape in the outline, relief
  shallow, paint flat).
- On the mesh: relief no deeper or prouder than 0.08 w; shape-tier pieces at least 0.03 w thick at every seen edge;
  repeats at most 6 a face; nothing under 0.04 w modelled.
- Each piece beside its material row's picture at the same view: the same edge language.
- The play-size test passes.
