---
name: character-from-drawings
description: Turns one character concept (a picture or a video) into a Roblox R15 and R6 avatar, part by part, the way Roblox itself builds avatars. A concept sheet for every Roblox body part and attached piece, each part built and checked alone in Blender, assembled on Roblox's own joints, painted from its sheet, played with your own animations, exported and filmed. A builder agent (GPT-6.3 Astra in Codex with the SVG & 3D Design plugin, or another agent that runs Blender scripts and looks at pictures) builds; the assistant running this skill sets up, relays and checks. Use when the user says "make this character into a model", "build them from the drawings", "character from drawings", "run the character skill", or brings character art for a blocky Roblox avatar.
---

# Character from drawings

One concept in, a Roblox character out. Roblox already builds every avatar from parts on joints, so this skill does
the same: it splits the character into Roblox's parts, gives every part its own concept sheet, builds and checks each
part alone, puts them together on Roblox's joints, paints each part from its own sheet, and plays animations on the
result. Everything is built by script from numbers, so a fix is a change to a number and every version can be
rebuilt and filmed again.

Think of a film set. The builder is the sculptor who draws, measures and builds every piece. You, the assistant
reading this, are the runner: you set up the room, carry notes between the sculptor and the user, re-run the checks
and keep the record. The user is the director whose eye decides. The sculptor never hands the clay to the runner.

Fits: any character meant to be a blocky Roblox avatar (a person, a kid, a robot, a knight, a mascot, a humanoid
creature) in any outfit. Parts a character does not have (hair, muscles, a hat, a cape) are skipped and written so.
Not for: props, vehicles, non-humanoid creatures, or realistic characters.

## Who does what
- **The builder builds.** One builder session from step 2 to the end: every picture, measure, Blender script,
  render, comparison and fix. It looks at every picture it makes before using it. The skill was run with GPT-6.3
  Astra in Codex with the SVG & 3D Design plugin. Any agent that can run Blender scripts and look at pictures can be
  swapped in.
- **The builder reads the plugin's skill.** The SVG & 3D Design plugin gives the builder a skill (instructions), not
  tools. Switching the plugin on is not enough: in our runs no prompt told the builder to read it, and it never did.
  So every prompt starts: "Read the SVG & 3D Design plugin's skill first. Say in a few lines what it tells you to do
  for drawing and 3D work, follow it for all of this run's work, and in your report say where you used it."
- **You conduct, and never build.** You make the run folder, start and resume the builder, relay its questions and
  pictures to the user and the user's answers back word for word, re-run its checks on the files it hands back, and
  keep the record. You never write a build script, a muscle list or a shape for it, and never build a part yourself,
  even to "test an idea". An idea goes to the builder as a note. In one run the conductor took over after feedback on
  a forearm and built seven rounds itself; each was worse, and none showed whether the builder's method would work.
- **The user judges.** Their eye beats any score. Nothing goes onto their Roblox account without their yes.

## Rules that always hold
- **It comes out looking like the concept, in "enhanced blockiness"**: still Roblox blocky, still 3D, never perfectly
  either. Body blocks keep their box shape (square ends and joints, small rounded edges) with any muscles carved and
  padded on top; clothes, armour, hair, hats and props are real 3D shells at the concept's size and place; everything
  small is painted. A style table's numbers never overrule the concept: where the concept shows more or less than a
  row allows, the concept wins and the brief writes this character's own range. A drawing that passes the numbers but
  does not look like the concept is not passed. See [roblox style](references/roblox-style.md) and
  [body styles](references/body-styles.md).
- **Real Roblox proportions win** over the drawing's. The drawing gives the look; Roblox gives the sizes: its default
  body scaled by the six body scales (`scripts/rig_points.py`), never invented sizes. A drawing's head that measured
  1.9 studs became Roblox's 1.16 to 1.25.
- **Where blocks meet stays flat.** Only the joint ends (shoulder, elbow, hip, knee, ankle, neck) and, on a side face,
  just the patch a neighbour touches (for an upper arm: the shoulder and underarm). Every other part of every face is
  free and carries the pads.
- **Limb blocks stay whole.** Never cut a body block or add a piece at a joint to hide a gap; fix joints through
  motion. Garments wrap the intact block; they never replace it.
- **Cloth that crosses a joint is split at the joint**, one piece per part it lies on, each owned by that part. A
  sash that was one piece on the lower torso got cut by the legs when running; split, its band stays on the torso and
  each tail goes with its own leg.
- **A concept sheet for every part before that part is built,** drawn new, never traced crops passed off as drawings.
- **One view per picture.** A whole sheet asked for on one page disagrees with itself (one try took nine attempts).
  Each view is its own picture, each later view given the finished ones as its guide; the sheet is pieced together
  afterwards (`scripts/sheet_join.py`).
- **The user's reference may disagree; the skill's own pictures may not.** Where the concept's views disagree, the
  builder works out the most likely 3D shape itself (the clearest view and the features the character is known by
  win), writes the choice and why in `brief.md`, and does not ask. Where the concept leaves something out (a hidden
  back, a piece too small to read), the builder designs it in the concept's style, marks it "inferred", and shows it
  with the concept art. Every picture the skill draws must agree with the others to the measured line below; a view
  that fails is drawn again with the agreeing views attached as its guide, never averaged in the build. The front
  wins a tie. After 3 tries on one view, carry on with the closest, marked open.
- **Agreeing means passing one measure.** `scripts/sheet_agreement.py` checks front against back flipped (at least
  90%), one 3D shape carved from every outline explaining each view (at least 90%), and shared widths and depths
  (within 5%); then, at the shared scale, every view's top and bottom within 5% of the piece's height. A piece that
  wraps another (hair on a head) is drawn on its blank base, so every view is one solid outline.
- **Scores use four sides only: front, back, left and right,** and only where the concept agrees with itself. The
  three-quarter is drawn as a reference for the eye and never scored: a square block turned 45 degrees could never
  match a drawn three-quarter, and chasing it made things worse.
- **A hex for every material,** sampled from that part's own lit area in the concept (the median of its pixels,
  never a nearby colour of another material, never a named colour from memory), written into every prompt for that
  part. A hat came out the trim's gold twice because the brief listed "4 to 6 colours" and none was the hat's.
- **Attached pieces get their own size and place,** measured on the concept, never the owner part's size copied. A
  hat that copied the torso's size came out three quarters too small and hung off the back, and every other check
  passed it.
- **The same locked cameras on every sheet.** Orthographic, Blender +Z up, the character facing -Y: front 0, left
  three-quarter 45 (reference), left profile 90, back 180, right profile 270, pitch and roll 0, one pivot and span per
  subject for the whole run (`scripts/sheet_cameras.py`).
- **The shape follows the drawing, never the moves.** An arm passing through the head, hair, hat or body is the
  animation side's job. Never shrink, move or trim a piece to clear an arm; arm contacts are measured and written
  down for whoever makes the animations, and never fail a build here.
- **R15 and R6, always both,** from the same parts and the same size table.
- **One scorer.** The match to a sheet or the concept is measured one fixed way for every version and every builder
  (`scripts/outline_match.py`), never a builder's own method. Six builders that each scored themselves gave numbers
  nobody could compare.
- **Numbers first, then eyes.** A number finds what moved; it cannot see structure. A hair passed at 84% outline and
  still looked like an artichoke inside. A tool's own "passed" is not evidence.
- **Keep the best, one change a round, stop.** Each round makes one change and is compared with the best so far,
  view by view. A round that is not clearly better by eye goes back to the best. After 5 rounds (8 for muscles), or
  when a round is not better, the best version is kept; if a bar still fails it is marked open with its numbers.
- **Finished means every bar passed, not every step visited.** An open item makes the run FAIL, and the report says
  so on its first line. An open item never blocks the rest: the run carries on through every later part and step, so
  the report shows the whole character with its open items. One run built the hair six times, then stopped with no
  avatar. A builder never hands back "what I would fix next" in place of doing it, and a brief never asks for that list.
- **Keep every version** and what the user said about it.
- **The user sees videos, never stills,** for anything that turns; labels on every picture.
- **Run one heavy job at a time.** Blender runs and batches of picture calls are memory heavy; do not start two at
  once on one machine.

## Before you start
- The concept (one picture or one video) and the user's brief. Check: you have it, and the changes the user allows are
  written down.
- The picture allowance: **100 pictures a run** unless the user gives another number. A character with about 13 parts
  and pieces needs about 70 first tries (4 whole views, 5 views each). Split it before the first picture: at most 75%
  for steps 3 and 6 (first tries and retries), the rest held back for redraws that step 9 sends back. When the
  drawing share runs out, a view still disagreeing is carried as its closest try, marked open. One run spent all 150
  on drawings, so a bad view could not be redrawn later. Check: `inventory.json` keeps the count and both shares.
- The cost, told to the user before any run starts. Our builder runs read tens of millions of input tokens (most of
  it cached; one continued run about 38 million, a limbs redo about 82 million) on the user's own plan.
- The kit: `python scripts/kit_check.py --blender <path to Blender 5>` (with a Python that has numpy, Pillow and
  SciPy, and FFmpeg on PATH or `--ffmpeg <path>`). Check: it ends PASS. A machine that fails is fixed before the run
  starts, never during it. The measuring tools run with that Python, never Blender's own (it has no Pillow or SciPy).
- The rig sizes: `python scripts/rig_points.py R15` and `R6` (from `references/standard-rigs.json`, Roblox's default
  rigs measured in Studio). Check: R15 stands 5.458 studs at scale 1, R6 5.000.
- A triangle budget for the whole character if the user wants one (none by default). Roblox's per-mesh limit always
  applies: look it up in Roblox's current documentation, never from memory.

## Starting the builder
The builder works in one **run folder** and should read only that folder. Make it like this:
```
characters/<name>/run/
  concept/    the user's concept art as given, never edited
  skill/      a copy of this skill folder (no caches, no old versions: the builder reads every file it is given)
  examples/   optional: earlier results, good and bad, each with one line on why
  show/       where the builder puts each ready batch for you (see "Show as you go")
  BRIEF.md    who the character is; the user's words so far, word for word; the rules above; the picture
              allowance; where the report goes; and the fence (below)
  TOOLS.md    the full paths of the Python (with numpy, Pillow, SciPy), Blender and FFmpeg the builder may run
  PROMPT.md   what to read in order and which steps to run
```
The fence, in BRIEF.md in these words: "Work only inside this folder. Use only the programs TOOLS.md names, by their
full path. Never read or write any other path, never open a connection of your own, never install anything, never
run git." Check: `python scripts/kit_check.py --run <run folder>` ends PASS, and `python scripts/kit_check.py --hash <run folder>/skill`
is written in BRIEF.md.

Start the builder on that folder with the prompt file. With Codex, the command we ran looked like this (flags from the
Codex version we used; check `codex exec --help` on yours):
```
codex exec --json --skip-git-repo-check --cd <run folder> -m gpt-6.3-astra \
  -c model_reasoning_effort="high" -c sandbox_mode="workspace-write" -c approval_policy="never" \
  -c 'plugins."svg-3d-design@openai-curated-remote".enabled=true' \
  -o <run folder>/last-main.md - < <run folder>/PROMPT.md > <run folder>/codex-main.jsonl
```
Resume the same session for later steps with `codex exec resume <session id> ...` and a new prompt file. Every resume
prompt starts: "Re-read BRIEF.md, show/NOTES.md and your rounds notes before anything else." A long session forgets;
the files are the memory. If a resume fails, a fresh session on the same folder works, because the state is in files.
On Windows PowerShell 5.1, pipe the prompt as UTF-8 (set `$OutputEncoding` to UTF-8 first), or every non-ASCII
character arrives as "?".

Know what you are agreeing to: the builder runs commands on your machine, and its prompts and pictures go to its
model provider. A sandbox setting is not a proven wall: in our setup the builder could not write outside its folder
but could still read much of the user's home folder. So the fence is words plus your check afterwards. After every
run, read its log (`codex-main.jsonl`: each `command_execution` item) for three things: every Blender command is the
builder's; no path outside the run folder other than the programs in TOOLS.md, and no connection it opened itself;
no install (pip, npm, a download). If you find either of the last two, stop and tell the user. Then check the skill
copy's fingerprint is unchanged, and that the builder's report matches its files.

## Steps
Copy this checklist and tick it as you go. Step 1 and the hand-offs are yours; every other step is the builder's.

**Stage 0 · Set up**
1. **The run folder and the builder.** Make the run folder ("Starting the builder"), write `builder.json` in it
   (model, app, plugins, Blender version). Check: `kit_check.py --run` passes; the user agreed to the cost.

**Stage 1 · One concept in**
2. **Questions, then the brief.** The builder's first session reads the folder and writes `show/01-questions/`: up to
   4 questions with 2 to 4 options each, its recommendation first, only what the concept and brief leave open, and the
   goal restated in 2 or 3 lines. Then it stops. You put the questions to the user, write the answers into `BRIEF.md`
   word for word, and resume. The builder then writes `brief.md`: who the character is in 10 lines; a hex for EVERY
   material the concept shows (skin, each cloth, leather, metal, hair), sampled as the rules say; the features it is
   recognised by; the allowed changes; which detail is shape and which is paint; the frame's six Roblox body scales
   and each region's style row from [body styles](references/body-styles.md) (or a custom row). From a video, pull the
   clearest frame at each angle (`ffmpeg -ss <t> -i <video> -frames:v 1 <out.png>`).
   Check: every question answered or its recommendation taken and marked so; every view used is marked supplied (from
   the concept) or drawn (made by the skill).
3. **The whole character, four views.** Front first, then left profile, back and right profile (and a three-quarter
   for the eye), each made with the finished views attached as its guide, on the locked cameras: orthographic, chest
   height, same scale and light, plain background, no floor, no text. A picture the image tool refuses is reworded,
   never resent as it was. Piece them together with `scripts/sheet_join.py`.
   Check: `python scripts/sheet_agreement.py <out.json> front=<png> side=<png> back=<png>` prints PASS, and every
   feature seen in two views is the same in both; a failing view is drawn again (Rules). As soon as they pass, the user
   is sent them (step 7) and the run goes on.

**Stage 2 · Split into Roblox parts**
4. **The part map.** Write `inventory.json`: R15's 15 parts (Head, UpperTorso, LowerTorso, and each UpperArm,
   LowerArm, Hand, UpperLeg, LowerLeg, Foot), then every attached piece (blank head, face print, hair, each garment
   piece, each accessory). Each entry: the part it attaches to; its Roblox size (`rig_points.py`, a body part) or its
   OWN size and place measured on the concept's whole views (an attached piece: width, height and depth in studs at
   the head scale, where it sits on its owner, and what it rests on or hangs from); its contact areas (its joint ends,
   and each patch of a side face a neighbour touches at rest, by direction and span of its height; the left upper
   arm's shoulder and underarm is `-X:0-0.35`; `python scripts/contact_edges.py -X:0-0.35` names the edge it makes in
   each view); its sheet's file; the pictures it used; its material hex; and its forms, each with its size and tier
   (shape, relief or paint; [roblox style](references/roblox-style.md)). R6 uses the same sheets: its arm is the upper
   arm, lower arm and hand seen as one block; the same for the leg and torso.
   Check: every attached piece has its own size and place from the concept; every form has its tier.
5. **Mirror or not, and split the cloth.** A left and right pair shares one sheet and is mirrored, unless the concept
   differs by side (a knot on one hip, a strap across the chest): those get both sides. Every cloth piece that crosses
   a joint is split at it, each piece owned by the part it lies on.
   Check: every mirrored pair, one-sided detail and cloth split is marked in the inventory.

**Stage 3 · A concept sheet for every part**
6. **Draw each part alone.** For each inventory entry: front, left profile, back and right profile of that part
   alone, in its assembled pose (a three-quarter for the eye), plus the top, underside or joint face where it explains
   the shape (hair from above, a sole, a cuff). One view per picture, at Roblox proportions and in the Roblox look,
   with the whole-character views as the guide, on the locked cameras. A printed face is three entries: the blank
   head, the hair and the face print; features go on a flat print, never on the head's shape. Body parts start cut
   from the concept's own views, then cleaned and filled where the concept hides them. Arm, leg and torso prompts name
   the contact areas in every view ("the joint ends top and bottom stay flat; the top third of the image-left edge,
   the shoulder and underarm where it meets the torso, stays straight; the muscle pads everywhere else"), because a
   part drawn alone cannot see its neighbour. Hair is drawn by [details](references/details.md), part 1.
   Check: `sheet_agreement.py` PASSES for each part's views (with `top=` where drawn) and they tell one 3D story: every
   gap, opening or lock seen in one view is where the others say it is. `python scripts/concept_match.py ...` PASSES
   for each scored view against the concept's own crop at that angle, with `--mirror` and `--part-color`
   ([concept match](references/concept-match.md)); a view it sets aside is written with the reason it printed. For
   body blocks, `python scripts/body_style.py <view> --contact <spec>` PASSES (the spec `contact_edges.py` printed), and
   its round and swell land near the same tool's numbers on the concept's crop at the same angle (never lower a number
   by flattening pads the concept shows). Each view is judged by eye beside the crop: the same forms, the same count,
   the same colour, the same silhouette. No part is built without its sheet.
7. **Show the user the concept art, then go on.** The moment the whole views (step 3) and then the part sheets
   (step 6) pass, send the user a short labelled video turning through them, with the frame and each region's style
   row named, and carry on without waiting. Their answer, whenever it comes, goes into `brief.md`, and the parts it
   touches are redone from the step it changes.
   Check: each batch was sent the moment it passed; every answer is in `brief.md` and acted on.

**Stage 4 · Measure with the ruler**
8. **Sizes, at one scale.** Register each view to the head and neck joint, one uniform scale per view, fixed across
   revisions; turn head units into studs from the rig's head; snap every body part to its R15 and R6 size. For each
   recognised feature, trace the inner forms, gaps, overlaps and cross-sections ([picture
   dissection](references/picture-dissection.md)), seen against inferred. Then, for every sheet, the heights at that
   shared scale: `python scripts/sheet_agreement.py --heights front=<png>@<centre y>,<px per stud> side=... back=...`
   PASSES (every view's top and bottom within 5% of the piece's height; turning cannot change a height). A view that
   fails is drawn again from the reserve before its part is built. This catches what step 6 cannot: one hair view
   passed every scale-free check with its crown 0.17 stud low.
   Check: `sizes.json` gives every number its picture and transform; hidden sizes are marked estimates; every sheet's
   heights PASS.

**Stage 5 · Build each part alone**
9. **Each part, by script, the plugin's way.** In Blender, one build script for the run, every size a number:
   silhouette and proportions first, then real depth; body blocks stay Roblox boxes; garments wrap the intact blocks
   with real thickness. Bevel and unwrap every piece. Each piece carries a custom property `limb` naming its owner part.
   Carved blocks (torso, arms, legs) get their muscles from a list with `scripts/clay_muscles.py`, tuned round by round
   on `scripts/clay_compare.py` ([details](references/details.md), part 2; [clay muscles](references/clay-muscles.md)).
   Check, per part, before the next starts: render it alone on its sheet's cameras; `python scripts/outline_match.py
   <part>-outline.png front=<sheet front> <render front> side=... back=... right=...` written beside the last and best
   versions; a look from a second angle (floating bits, stretched shapes). Every carved block (head, torso, arms, legs,
   hands, feet: parts whose forms are a few big pads), before paint: a CLAY render on each sheet camera under the
   sheet's light, and `python scripts/form_match.py <sheet view> <clay render>` PASSES on every scored view (forms at
   least 0.50, depth 0.50 to 2.00); a view it fails while the clay reads as the drawing by eye is written with why.
   Pieces made of many small forms (hair, fur, cloud puffs) are not scored by form_match: their shading lines up only
   lock for lock, so even good hair fails it. They are judged in step 9b. If raising one view's match keeps lowering
   another's, two views cannot both be true: send the part back to step 6 to redraw the wrong one, then resume.
9b. **The hard pieces, up close.** The hair first, then any piece the character is known by (a hat, a cloud, a cape):
   built alone, painted from its sheet, and filmed alone, turning, beside its sheet at the same camera and size, close
   enough that it fills the frame. By [details](references/details.md): hair by part 1 (`scripts/hair_check.py like`
   and `model`), other pieces by part 3.
   Check, on every scored view: the outline at least 75% (`outline_match.py --bar 0.75`), measured together with the
   base the sheet draws it on and alone; every named form present and no form the sheet does not draw (tubes, beads,
   rows of the same lock); the paint shows strands and shading, not one flat colour.

**Stage 6 · Assemble on Roblox's joints**
10. **Put it together the Roblox way.** Each part to its Roblox joint point (`rig_points.py`), each attached piece to
    the part it names. One bone per Roblox part, Roblox's names; a piece gets its own bone only for motion it needs (a
    cloud's sway). Build R15, then R6, from the same parts:
    `blender --background --factory-startup --python-exit-code 1 --python <run>/build.py -- r15` (then `r6`).
    Check: both runs exit 0; posing each bone alone moves only its own part and the pieces it owns (look at a render).

**Stage 7 · Check the whole**
11. **Match the concept.** `outline_match.py` on the four sides, whole character against the concept views, and each
    named feature. Then every attached piece's size and place: `outline_match.py <piece>.png front=<concept>@<cy>,<ppu>,<cx> <render>@<cy>,<ppu>,<cx> ... --ref-color <piece hex> --model-color <piece render colour>`
    (the place from step 8), then `python scripts/place_check.py <piece>.png --whole <whole>.png --names front,side,back,right`.
    In Blender, every piece the concept shows resting on the body touches it (at most 0.05 studs off).
    Check: every view's match is written beside the last and the best earlier version's; a view that fell is fixed or
    its loss explained; every piece's place check PASSES, or after looking at its overlay it is written as hidden or
    thin, with why; nothing the concept rests on the body stands off it.
12. **Clay look, and the Roblox test.** A clay turn (`scripts/turn_film.py --clay`), close-ups of each recognised
    feature, and the character beside a default Roblox avatar (the R15 and R6 blocks from `rig_points.py`) at play size.
    Check: you looked before the user did; it reads as a Roblox avatar; every piece passes the
    [roblox style](references/roblox-style.md) checks and the play-size test at 120 pixels tall.

**Stage 8 · Make it move**
13. **Rig checks.** Both rigs build; each joint turned alone moves only its own part. An R15 elbow can open a gap at
    deep bends: fix it through motion (the forearm sliding into the upper arm), never by cutting a block. Arm clipping
    is not checked here.
    Check: on R15 and R6, each joint turned alone moves only its own part.
14. **Your own animations, the model's own checks.** Play your own animations on both rigs as they are, at least a
    run, a jump, a wave, a punch and a dance, plus any the brief needs, filmed. This step checks the model, not the
    moves: every piece stays on its owner part and moves with it; cloth that crosses a joint bends with the right part
    (a leg never cuts through a cloth tail it owns); nothing stretches, tears or floats; no skipped frames (play at the
    true time between keys, never the nearest frame of a 24, 48 or 50 fps clip).
    Check: each move's result on both rigs is written down; a model miss is fixed in the rig or the cloth split, never
    by changing a shape away from its sheet. Arm contacts (worst gap, share of the arm inside the body, frames) are
    written in `moves.json` for whoever makes the animations and are not counted here.

**Stage 9 · Paint from the concept**
15. **UV paint, each part from its own sheet.** Unwrap every piece, give each mesh its own picture, and paint each
    part from its own sheet: one picture each for the body blocks, the garments and the hair, closer ones for the head
    and hands. The hair keeps the strand lines and shading it passed step 9b with; a garment is painted on its own
    piece, never onto the block under it; the face stays a flat print unless the user asks otherwise; glow uses a
    material Roblox can show (Neon, or a picture that lights itself). Never project the drawing's colours straight
    onto the model: its highlights bake in and the front crumples. This skill ships no paint tool: use your own.
    Check: no stretched or smeared paint on any side; the painted turn still matches the concept's overlays; still
    Roblox blocky beside the default avatar.

**Stage 10 · Into Roblox**
16. **Export and reopen.** One GLB per rig (Blender's glTF exporter), one mesh per body part with its picture
    attached, attached pieces as their own meshes, and `parts.json` (owners, triangles, materials, picture sizes).
    Reopen each in a clean Blender scene and turn the joints. Run any technical checker for Roblox characters you
    trust on both.
    Check: every mesh is under Roblox's per-mesh triangle limit (looked up live); both rigs reopen and their joints
    turn.
17. **Studio, with the user's yes.** Only with the user's yes for that upload: import beside a default avatar in a
    test place, spawn, idle, walk, jump and the brief's moves, filmed.
    Check: the report keeps apart what passed in Blender, what was tested in Studio, and what is still open.

**Stage 11 · Film it**
18. **Every version on film.** A slow turn with one fixed camera (`scripts/turn_film.py`) for every version kept,
    clay and painted, the overlays, and the moves on one shared stage. Look at frames from several angles yourself,
    then send the user the video. Once a film is checked, delete its frames and keep the film.
    Check: you looked before the user did; the user saw films, not stills.

## Show as you go (`show/`)
The builder copies each ready batch into `show/NN-<what>/` (numbered from 01) with a `READY.txt` of one plain line,
and carries on without waiting. You watch `show/`, send each batch to the user as a labelled video, and write their
notes word for word into `show/NOTES.md`, which the builder reads between rounds. You are the second eye on every
compare picture: a fault you see goes back as a NOTE (what, which side, where), never as a fix.

## Done means
- Every bar in the steps passed; anything open got its rounds first, and an open item makes the report's first line
  FAIL. The hair and the other hard pieces were checked up close in step 9b.
- Every part had its own sheet and its own check before assembly; R15 and R6 from one size table; every view's
  match written against the last and best versions with the one scorer; it reads as a Roblox avatar beside a default
  one; the moves played on both rigs with the model's checks written; painted; both exports reopened with every mesh
  under the limit; the user has seen the films; nothing uploaded without their yes.
- The builder built every part; you built none (the log shows who ran every Blender command).

Report in this shape:
```
PASS | FAIL (<open items>)
Character: <name>   Builder: <model, app, plugins>   Conductor: <you>
Pictures: <n> of <allowance> (<whole views> + <part sheets for n parts> + <redraws> of <reserve>)
Sizes: head <h> studs, height <r15> / <r6> studs (sizes.json)
Match (one scorer, four sides): front <a>%, side <b>%, back <c>%, right <d>% (best earlier: ...)
Forms (form_match, carved blocks): lowest <part> <view> forms <f> depth <d>; passing <k> of <n>
Place (place_check): pieces passing <k> of <n>; open: <piece: why>
Hard pieces up close: <hair: ...>; <piece: ...>
Moves (your animations): <n> moves x R15/R6; model checks pass <k>; arm contacts written, not counted
Paint: <done / open>; Export: R15 <n> meshes, R6 <n>; largest <t> triangles (<limit>); reopened <yes/no>
Studio: <tested / not tested>
Open for the user: <their verdict, the upload, anything they must decide>
```

## Gotchas
- The builder had the 3D plugin switched on in every run and never opened its skill, because no prompt said to ->
  every prompt tells it to read and follow the plugin's skill and say how it used it; check the log and report.
- The conductor took over building after feedback and every round it built got worse -> the builder builds; feedback
  goes back as a note.
- Rounds kept going after one got worse -> keep the best, one change a round, stop when not clearly better.
- A three-quarter drawing could never match a square block turned 45 degrees, and the concept's own views disagreed
  in places, so scores chased contradictions -> four sides only, and only where the concept agrees with itself.
- A run drew all its sheets, built one piece six times, and stopped with no avatar -> a picture reserve, rounds with
  an end, and an open piece never blocks the rest.
- A hat came out the trim's colour twice -> a hex for every material, sampled from that part, in every prompt.
- A hat copied its owner part's size, came out too small and hung off the back, and passed every check -> each
  attached piece's own size and place from the concept, checked by `place_check.py`.
- An arm drawing was good (full muscles filling the face) and the built arm was a flat box with two balls stuck on
  top and the muscles only painted, and it passed, because the outline cannot see inside the outline -> every carved
  block's clay render is compared with its drawing (`form_match.py`).
- A first arm sheet had full muscles inside each face and a perfectly straight rectangle for an outline, and passed,
  because a style row said "box outline kept" -> carve and pad; a table's numbers never overrule the concept; each
  body sheet is judged beside the concept's crop on its silhouette too.
- A padded upper arm was drawn with the side that touches the torso padded in one view, because a part drawn alone
  cannot see its neighbour -> contact areas in the part map, named in every prompt, checked with `body_style.py --contact`.
  A first fix made the whole inner face flat; only the touching patch is.
- A builder redrew one arm view three times chasing a corner number and the third got there by flattening the pads
  -> each angle's numbers come from the concept's own crop at that angle; never lower a number by flattening pads.
- A hair sheet showed an opening in front where the back showed solid locks; the builder built between the two and
  no round could pass both views -> a view that disagrees is drawn again until the sheet tells one 3D story.
- Told to clear the arms by changing only the hair, a run spent six rounds trading the hair's fullness for arm room,
  ended thin and balding at the back, and the punch still hit it -> arm clearance is the animation side's job.
- A run's hair came back as puffy white tubes in even rows, with no bar it could fail, and the brief asked for "what
  you would fix next", so it listed the fix and stopped -> hair has its own up-close step (9b) with a bar, paint and
  a film; finished means every bar passed.
- Six builders drew few or no part sheets (two traced crops) -> sheets were optional in practice -> step 6 gates 9.
- All six builds passed their own still checks, then 0 of 60 animation clips came out clean in motion -> animations
  are a step of their own, every version.
- A later version improved the front and quietly lost the profile (80.7% -> 67.3%) -> compare with the best earlier
  view, not only the last.
- Projecting the drawing's colours onto an approximate surface baked its highlights in -> paint through UVs from the
  part's own sheet.
- New cloth broke through the body, and a front view hid a thin lapel -> fit every garment around the intact block
  and check it in profile.
- A failed picture call crashed a script while printing its reason on Windows (cp1252) -> print in UTF-8.

## Example
Version 2 of the skill, the one shown in our video, run end to end by GPT-6.3 Astra in Codex with the SVG & 3D
Design plugin. The character was a muscular blocky avatar with stylised hair, clothes and two attached accessories.
- **Pictures:** 22 part sheets from the 100-picture allowance; the four whole views were the user's own.
- **Build:** R15 and R6 built, assembled, UV painted (each mesh its own 1024 picture), exported and reopened in
  Blender.
- **Hair:** its sheet drawn on the blank head (agreement 97.5% mirror, at least 98.8% of every view explained) and
  built in 5 rounds to about 80% lowest outline.
- **Moves:** 5 moves on both rigs, all 10 passing the model's own checks with arm contacts handed to the animation
  side.
- **Limbs:** four limb sheets redrawn and rebuilt to a lowest outline of 80%; `form_match.py`, the body-style rows
  and the contact rules were added from that round so carved muscles are checked as shapes.

## Limits
- **Paint:** no paint tool ships here; step 15 is your own UV paint method.
- **Animations:** none ship here; play your own on both rigs. Fitting moves to a character's shape is the animation
  side's job.
- **Optimizing:** no optimizer ships here. `clay_muscles.py` keeps a full-detail copy and cuts the game piece with a
  plain decimate; baking detail onto a light mesh is left to you.
- **Body scales:** `rig_points.py` scales by height, width, depth and head only; body type and proportion change the
  part meshes and are not modelled. Read those sizes from Studio.
- **Studio:** importing, testing and uploading are done by you in Roblox Studio, with the user's yes.
- **Bars:** the bars point; the user's eye decides.
- **Builder:** built and run with GPT-6.3 Astra in Codex. Another agent that runs Blender scripts and looks at
  pictures can be swapped in.
