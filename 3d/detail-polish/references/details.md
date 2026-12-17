# The hard pieces up close: hair, muscles and small details

Read this when you run `detail-polish`: the rules first, then the part you are about to run, whole. Think of a
figure painter's last pass: the hair sculpted lock by lock, the muscles pressed into the clay, the buckles and trim
added. A part the character does not have is skipped and written so.

## Rules for every piece here
- **The builder does it all.** It draws, writes the lists, builds, looks and changes its own work. The conductor only
  relays the user's notes, keeps the record, and re-runs the checks on the handed-back files. Running a check is not
  building.
- **The concept is the target.** Each piece is checked against the concept's own view of it, never only against
  the builder's own drawing. A drawing can agree with its other views and still be the wrong hair.
- **Four sides are scored:** front, back, left and right. The three-quarter is drawn as a reference for the eye and
  never scored. Score only where the concept's views agree with each other.
- **Keep the best, one change a round, stop.** Name three differences you SEE, change only what causes them. A round
  that is not clearly better by eye goes back to the best, and that piece stops there (5 rounds at most, 8 for
  muscles). Then the best version is kept, marked open with its numbers if a bar still fails, and the run goes on.
- **Shape or paint, decided once** by the calling skill's style page. Never read a shape from a drawing's shading:
  the shading is the light, not the shape. It gives crumples and spikes.
- **Shown on film, up close.** Each piece is filmed turning beside its sheet at the same camera and size, filling the
  frame, then on the whole body. The user judges by eye.
- **Flat where blocks meet:** no detail on a joint end or on the patch a neighbour touches.
- **The shape follows the drawing, never the moves.** Never thin, move or trim hair, a hat or a cloud to make room
  for an arm. In one run, six rounds of trading hair fullness for arm room left the hair thin and balding at the back,
  and the punch still hit it, because the move drove the fist into the head itself. Arm clearance is the animation
  side's job.

## Part 1: hair
Hair is the piece builders get wrong: in our runs it was the worst part of every early build. It goes wrong in two
places. First the **drawing** drifts: a builder redraws the hair in its own idea and then builds that faithfully.
Then the **build** goes thin: thin round tubes with nothing under them read as strings, or puffy tubes in even rows.
Good hair is one big mass first, then broad overlapping locks, checked against the concept.

### When the pictures disagree (they always do)
The concept's views will not agree exactly, and no image model's drawings will agree exactly with the concept or
with each other: locks move, counts change, the crown sits higher in one view. That is a limit of the image tools,
not a fault to chase. The goal is good-looking hair that reads as the concept's hair from every side.
- **The hair card is the one truth.** Where pictures disagree, pick one reading, write it on the card with its
  reason ("front shows 5 fringe locks, side shows 3: chose 5, the front is the clearest view of the fringe"), and
  from then on every drawing and the build follow the card.
- **Which picture wins:** for each part, the concept view that shows it most directly (the fringe: front; the nape:
  back; the side sweep: profile); for the overall look, the concept's main picture; where the concept shows nothing,
  the caller's style, marked "inferred" on the card.
- **What must match the card:** where the hair covers and how far out it reaches, the masses and which way each
  flows, the big locks (count within one, width against the head), the named forms, the colour. **What may differ:**
  a lock's exact place, the curl of a tip, small locks, strand lines.
- **At most 3 drawings for any one view,** then keep the closest, write what still differs and why, and go on.

### Steps
1. **Write the hair card from the concept:** where the hair covers (nape, ears, forehead), the main masses and their
   growth (crown, sweep, parting), how many big locks show front and back and how wide each is against the head, the
   tips, the fringe, the crown from above, the colour (sampled hex) and shading, the skin colour (sampled hex), and
   the named forms (for example: swept locks that taper to curled tips, layered front to back, a crown whorl from
   above). Check: every line is seen in the concept or marked inferred; none comes from a later drawing.
2. **Cut out the concept's hair:** a copy of each concept view with everything but hair and head removed, on a plain
   background, the hair's own pixels untouched. Check: laid over its concept, each cut-out's hair edge has not moved.
3. **Draw the hair sheet on the blank head,** one view per picture (front, left profile, back, right profile, top,
   and a three-quarter for the eye), on the locked cameras; the sheet's agreement and height checks pass
   (concept-views, steps 3 and 4). Then run:
   `python scripts/hair_check.py like front=<sheet>@<cy>,<ppu> side=... back=... --ref front=<cut-out>@<cy>,<ppu> ... --skin <R,G,B> --head <w>,<h> --out <folder>/like`
   (`<cy>,<ppu>` is each picture's head-centre row and pixels per stud, from the calling skill's sizes step.)
   Check: by eye each view reads as the same hair as its concept view; `LIKENESS PASS`, or for each view under the
   bar the reason written (where the concept disagrees with itself and the card chose otherwise).
4. **Draw the build-order sheet:** the same hair on the bald head in 4 to 6 stages, one row a stage: stage 1 the one
   mass over the scalp alone; then the locks added group by group in the order they grow over each other (crown and
   crest, temples and sides, cheek and nape, back); the last row is the hair sheet itself. In each row the locks new
   at that stage are one strong colour that is not skin or hair, earlier ones plain. Check: stage 1 covers the scalp
   wherever the sheet has hair; every lock on the card is in one stage.
5. **Build it stage by stage, by script from numbers.** The one mass first, then each stage's locks from root to tip
   along the growth. A method that worked (an accepted hair):
   - A lock is one sweep: a curve through 5 to 7 points from root to tip, smoothed (a Catmull-Rom spline, about 17
     rings along it), each ring an ellipse of about 10 sides with its own half-width and half-depth, turned to face
     the lock's flat side. The last point's sizes are near zero, so the lock ends in a tip.
   - The mass: one broad sweep from the crown back and down to the nape, a full shell under everything.
   - About 25 to 30 locks in groups (a crown parting, a crest, temple locks, side sweeps, cheek and nape tiers, back
     cascades). At their widest each lock is about a third to a half of the head's width across, about 1.2 to 1.4
     times wider than deep, tapering only in its last third. Roots start inside the mass and neighbours overlap, so
     no scalp shows. The two sides differ a little, so the hair is not a mirror copy.
   - That hair was about 10,000 triangles. A failed one with 36 thin round tubes and no mass was 18,000 and looked
     worse.
   Check: each stage looks like its drawn row before the next is added; within the triangle budget; no lock a round
   tube thinner than a twentieth of the head.
6. **Check the model against the sheet:**
   `blender --background --factory-startup <model.blend> --python scripts/hair_masks.py -- <folder>/masks <hair object> <head object>`
   then `python scripts/hair_check.py model front=<sheet>@<cy>,<ppu>,<folder>/masks/front.png side=... back=... right=... --skin <R,G,B> --out <folder>/model`
   Check: `MODEL PASS`. If not, the overlays show where: red drawn not built, blue built not drawn, yellow bare head.
7. **Paint it** from the sheet (the calling skill's paint step): strands and shading, never one flat colour. Check: up close, strands and
   shading show on every side.
8. **Film it** turning (front slowly, a quick spin, the back slowly) beside the concept at the same size, in the
   same light. Check: every named form ticked; no strings, tubes, bare scalp, rows of one lock or spikes the concept
   lacks.

Report line: `Hair: like <PASS|FAIL> (per view), model <PASS|FAIL> (per view), rounds <n>, open: <what or nothing>`.

Limits: treat a number as a pointer and let the user's eye decide. Hair close to skin colour may blur the masks; give `--skin` from the card.
Fur, manes and beards may use these steps; the checks assume hair on a head.

## Part 2: muscles on carved blocks
Think of a sculptor pressing a few lumps of clay onto a block and smoothing them in: few, in the right places, with a
crisp crease where two meet. It fits any carved block (an arm, a leg, a torso, and a hand, foot or head whose forms
are a few big masses). A character with no muscles in its concept skips this part.

- **Few masses, largest first.** A starting point from an upper arm that worked: 3 to 7 masses a face, each standing
  out about 0.065 to 0.15 block widths. A part whose drawing shows more (a torso's chest and abs) may have more, with
  the reason written.
- **Depth comes from a part the user already accepted** on the same character. "Less defined" means softer edges at
  that depth, never shallower forms: a lower arm built shallower (its tallest form under 0.09 of the block width)
  read as a plain box on the body film.
- **Long forms are one shape.** Decide from the sheet which forms are long ridges (a forearm's, a shin's). The shared
  tool makes only round masses; a row of overlapping round masses for a long form broke into lumps after 8 rounds.
  Build a long form as ONE tapered shape along its axis in your own copy of the tool, and say so in the report.
- **Change the list, never the shared tool.** If the tool stops you, work round it in a copy under
  `parts/<Part>/tool/` and say exactly what you changed.
- **Build the plain way.** The tool's blended build (a top-level `"blend"`) melted masses together; a list of 27
  masses with corner bridges stacked into lumps down every edge. Few masses, none on the corners.

Steps, one part at a time, a left part first and its right mirrored:
1. Write `parts/<Part>/muscles.json` from the drawings (format: [clay muscles](clay-muscles.md)). Every face has its
   masses or a reason for none; nothing in a contact patch or on a joint end.
2. Build with `scripts/clay_muscles.py` (in Blender). Check: exit 0, within the triangle budget, no warning of a
   muscle past the face's edge.
3. Compare with `scripts/clay_compare.py` and LOOK at the picture: the drawing above, the clay below, four sides.
4. Name three differences you see in `parts/<Part>/rounds.md`, change only the entries that cause them, build again.
5. Film the best round turning, clay and then on the body in the body's own skin colour. Check: on the body film at
   play size every face's forms can be SEEN; a face that reads as a plain box is a difference for the next round.

Report line: `Muscles <Part>: best round <n> of <n>; masses per face <front>/<side>/<back>/<inner>; long forms <n>; open: <what>`.

## Part 3: small details and the pieces a character is known by
A hat, a cape, a halo, a weapon, a cloud, and the small things (buckles, buttons, trim, seams, a face print).
1. **Write the named forms first** from the concept: for each known piece, what it has (for example a cloud: round
   puffs with spiral swirls, an arc behind the head, small puffs floating free) and its own size and place from the
   part map, never its owner part's size copied.
2. **Build it alone**, by script, from its sheet: big forms as shape, the rest as paint. A piece resting on the body
   touches it (at most 0.05 studs off). Check: model-check's `outline_match.py` at least 75% on four sides, measured with
   the base its sheet draws it on and alone; model-check's `place_check.py` passes for its place.
3. **Paint the small things** from the sheet, each in the concept's sampled colour. Check: no form the sheet does not
   draw (tubes, beads, rows of one shape); not one flat colour where the concept shows shading.
4. **Film it** turning beside its sheet up close, then on the whole body. Check: every named form is seen in the film.

Report line: `Small details: <piece: verdict>; open: <piece: why>`.
