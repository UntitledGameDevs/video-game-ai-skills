---
name: voxel-from-drawings
description: Use when the user says "make a voxel model", "voxel boss", "voxel pet", "voxel creature", "simulator pet", "build this in voxels", or brings an idea or drawing for a chunky, toy-like Roblox creature. Turns one idea or drawing into a finished, rigged and animated creature of any kind (boss, monster, pet, caster, flyer, beast) in the chunky style of the pets in popular Roblox simulator games. A builder agent (GPT-6.3 Astra in Codex with the SVG & 3D Design plugin) draws and builds in Blender; Claude sets up the run, relays and checks, and never builds. Not for Roblox R15 or R6 avatars, props or buildings.
---

# Voxel creature from one idea

One idea (a sentence) or one drawing goes in. Out comes a chunky, toy-like creature like the chunky pets of popular
Roblox simulator games. It is built in Blender from 60 to 160 named chunky parts (faceted blocks, tubes, rings and
blades), each one flat colour, rigged with its own bones, and filmed moving as it would in a game. It is not a Roblox
avatar: no R15 or R6, any body shape at all.

"Voxel" here is a STYLE, not a grid. A build made of true unit cubes looks clever but reads as a noisy jumble, and it
is not the look players know. The bar is the chunky pets of popular Roblox simulator games (a stag, an ice dragon, a
tiger, a fox spirit, a phoenix, a gorilla king): low-poly, chunky, faceted, solid colours, crisp edges, toy
proportions.

## Which models it fits
Any creature or character in this style: a humanoid boss, a robed or floating caster, a four-legged pet or monster, a
flyer, a serpent, a blob. Every model is made the same way from its own concept; nothing in the steps belongs to one
model. Pieces a model does not have (wings, a tail, floating orbs) are skipped and written so. Not for Roblox avatars
on R15 or R6, props, buildings or terrain.

## What you need
- Blender 5, Python 3 with Pillow (for `views_agree.py` and `studs/make_stud.py`), and FFmpeg (to turn frames into
  videos). `voxel_check.py` needs only Python's standard library.
- The builder: Codex with the model GPT-6.3 Astra (high reasoning effort) and the SVG & 3D Design plugin turned on.
  You can swap in any agent that can run Blender scripts and look at the pictures it makes: the
  steps assume a builder that checks its own work by eye.
- Run one heavy job (Blender, rendering, picture generation) at a time on one PC. Two Blender runs side by side can
  run a machine out of memory and spoil both.

## Who does what
- **The builder builds** [checked after every run from its command log]: one session from the questions to the end,
  every picture, part, rig, move, film and check. It looks at every picture it makes before using it.
- **The builder uses the 3D plugin** [checked from its report and log]: every prompt tells it to read the plugin's
  skill (`svg-3d-design`) first, follow it for all drawing and 3D work, and report where it used it.
- **Claude conducts and never builds**: makes the run folder, starts and resumes the builder (see "Starting the
  builder" below), relays questions and pictures to the user and their answers back word for word, checks each report
  against the files and the log, and keeps the journal. A note about a build goes to the builder as a note, never as a
  fix.
- **The user judges** [prose]. Their eye beats any score. Nothing is uploaded anywhere without their yes.

## Rules that always hold
- **The chunky style, never a cube grid** [enforced by `voxel_check.py --style`]: 60 to 160 parts, each named for
  what it is (Torso, Thigh_L, Horn_R, Claw_L_2, ManeTuft_5). Each part is a simple chunky solid: a tapered block, a
  faceted tube of 8 to 10 sides, a square-section ring, a pointed blade or spike, a curved sheet with thickness. Round
  forms (heads, chests, limbs) are faceted lofts: they read round from every side, with visible flat facets. Parts
  may tilt and turn to follow the form; joints overlap a little so nothing gaps. NEVER a grid of unit cubes (curves
  turn to staircases and the body to a noisy jumble) and never smooth subdivided blobs.
- **Flat colours, one material per colour** [enforced by `voxel_check.py --style`]: 4 to 32 colours from the concept,
  no picture textures, no noise, no bump, no random light and dark patches. Light and shadow do the shading.
- **Detail is real geometry** [prose; step 6's check]: brows, fangs, claws, toes, belly plates, scales as a few big
  layered plates, gems: each its own part. Fur, manes, feathers and flames are a few BIG jagged pointed tufts at the
  edges of forms (shoulders, elbows, wrists, ankles, neck), never noise everywhere. If a detail cannot be named as a
  part, it is not needed.
- **It looks like the concept** [steps 3, 6 and 8]: outline, proportions, colour placement and the pieces the
  creature is known by. Compare four sides only (front, back, left, right), and only where the concept agrees with
  itself (`views_agree.py`).
- **The concept is a render of a finished chunky model, never pixel art** [prose; step 3's check]: drawn in the style
  above (chunky faceted parts, flat solid colours, crisp edges, toy proportions), every face lit (a key light, soft
  fill, a shadow on the ground), a plain light grey studio backdrop, glow used sparingly. It must look like a pet or
  boss from a top Roblox simulator game. A flat 2D pixel-art drawing, or a body made of thousands of small cubes, is
  rejected on sight.
- **The concept is drawn in a simple neutral pose** [prose; step 3's check]: the body laid out straight and level,
  limbs down and clearly spaced, symmetrical, no coils, twists or crossings, so every view is the same model turned on
  a turntable. Keep the creature's natural line (a sloped back flowing into the tail, weight on bent legs, realistic
  proportions); never stiff. The creature stands alone on the studio floor: no base, clouds or props (those are
  separate models, made later if at all). Coils, curls and dramatic poses come from the rig and the moves, never from
  the concept. For long bodies the side view is drawn first, and every other view is checked against it (length,
  height, limb places, spans).
- **One view per picture** [prose]: every concept view and part view is its own picture, guided by the first view;
  never one crowded sheet with every angle. Crowded sheets come out with each view a slightly different creature.
- **Big read first** [prose]: it must read as what it is from far away at play size (a small thumbnail of the front
  view) before any small detail is placed.
- **Moving parts are separate** [prose; step 9's check]: a part that moves on its own (head, jaw, limbs, tail
  segments, wings, floating orbs, rings, hands) is its own part with its own pivot, parented to the part it rides.
- **Effects are separate from the model** [prose; step 9's check]: fire, breath, magic and the like are never baked
  into the creature's mesh. At rest the mouth is closed and plain; the jaw is its own part on a jaw bone so the rig
  opens it; the effect comes out of a named socket (an empty such as `MouthFire`) where the game attaches its own
  effect. Film-only effects are separate objects, kept out of the creature's export.
- **One fix round, then stop** [prose; step 8]: after the build, compare the four renders with the concept view by
  view, fix everything found in ONE round, render again, and stop. What is still off is written as known limits.
  Never loop. The user's notes start the next round.
- **The user sees videos, never stills** [prose], labelled, for anything that turns or moves.
- **One heavy job at a time** [prose]: every Blender, render and picture step runs alone on the PC.

## Steps
Copy this checklist and tick it as you go. Step 1 and the hand-offs are Claude's; every other step is the builder's.

1. **Run folder (Claude).** Make one folder for the run, for example `characters/<name>/run/`, with:
   - `concept/`: the user's drawing, or empty when the run starts from an idea;
   - `skill/voxel-from-drawings/`: a copy of this skill folder (no `__pycache__`);
   - `show/`: where the builder puts each batch for the user;
   - `BRIEF.md`: the user's words word for word, the rules above, the picture allowance (how many pictures the
     builder may make), the size, and a Tools section with the full paths to the user's own install of Blender 5,
     Python 3 (with Pillow and numpy) and FFmpeg;
   - `PROMPT.md`: the first prompt (see "Starting the builder").
   Check: `python <skill>/voxel_check.py --run <run folder>` ends PASS; the user was told what the run will cost and
   what the builder can see (both in "Starting the builder").

2. **Questions first (builder, then the user).** The builder writes `show/01-questions/`: up to 4 questions with 2 to
   4 options each, its recommendation first, each with a picture where a picture helps. When the run starts from an
   idea, question 1 is the idea itself: three ideas, each a name and two lines. It also states the size it proposes in
   studs (a boss about 12 to 20, a pet about 2 to 5) and runs one Python line (`import PIL, numpy`) to prove its tools
   work. Then it stops; Claude relays.
   Check: every question answered, or the recommended option taken and marked so.

3. **Concept (builder, pictures).** When there is no drawing: renders of the creature as a finished chunky model (the
   rule above), in a simple natural pose. For long bodies the side view comes first, then front, back, the other side
   and the hero three-quarter, each its own picture guided by the first, all on the same plain light grey studio
   backdrop, then put side by side and labelled. When there is a drawing: the missing views, the same way. The palette
   comes from the concept: `palette.json`, every colour named, with its hex and where it is used. Then
   `python <skill>/views_agree.py --front front.png --back back.png --left left.png --right right.png --out show/02-concept/agree`
   checks that the views show the same creature (front against the mirrored back, left against the mirrored right).
   Check: every view is a lit render of chunky faceted parts in flat colours, not a flat drawing or a cube mass; both
   pairs reach the overlap bar (0.85 by default, a starting point) or the rows that differ are written down and
   judged by eye; the front reads at thumbnail size; the user has APPROVED the views before any build starts.

4. **Read the sheet (builder, before building).** Write `sheet-read.md`. Ignore titles, labels and backdrop. From the
   FRONT view pick a scale (pixels to studs at the agreed size) and write the height of every landmark (feet, knees,
   hips, waist, chest, shoulders, chin, eyes, head top, horn tips) and the width of the feet, legs, torso, arms and
   head; from the SIDE view the depth (how far the head, chest, tail and feet reach). Write the posture (where the
   head sits, the stance, where the hands hang). Write the parts list with counts, big to small: BIG (the body masses
   that make the silhouette), MEDIUM (limbs, tail segments, mane blocks, horns), SMALL (fingers, claws, toes, eyes,
   fangs, brows, spikes, tufts). In `palette.json`: one hex per colour, picked from that part of the concept, and
   which parts glow (usually eyes and a few gems). Where the views disagree: the front wins for width and height, the
   side for depth.
   Check: every landmark has its number and the picture it came from; the parts list has 60 to 160 parts.

5. **The builder's own kit.** Write `kit.py`, the builder's own small set of Blender helpers: set up the scene and the
   model's root; add a palette colour as one flat material; a tapered block; a faceted loft from cross sections (for
   torso, neck, limbs, head); a faceted tube; a square-section ring; a blade or spike; a curved sheet with thickness
   and a trim strip; a gem; mirror a part left and right; a studio (key, fill and back light, grey floor); and
   `render_sheet`, which renders the front, left side, back, right side and hero views at the same scale plus one
   side-by-side picture. For the four flat views use an orthographic camera at the same ortho scale for all of them,
   level (no tilt or roll), aimed at the model's middle. With Blender's Z up and the model facing -Y, put the camera
   at `target + distance * (sin(yaw), -cos(yaw), 0)` and point it back at the target: yaw 0 is the front, 90 the
   creature's left side, 180 the back, 270 its right side.
   Check: a test part of each kind renders; the kit and its test picture are in `show/03-kit/`.

6. **Build, big to medium to small (builder, by the plugin's method).** The model faces the camera's front; paired
   parts are mirrored. BIG first: torso, hips, neck and head as lofts (the torso 5 or 6 sections, swelling at the
   chest and narrowing at the waist), then the block-out is filmed turning beside the concept. MEDIUM: each limb
   segment its own loft, joints overlapping slightly; the tail as a chain of tapering segments; horns, mane blocks.
   SMALL: hands and feet as a block each with separate finger and toe blocks set a little forward; claws and fangs as
   blades; the FACE gets the most detail (it is what players look at): brow ridges angled for expression, the muzzle,
   eyes that glow, the mouth, fangs. Fur and manes as a few big jagged tufts at the edges. Save the .blend after each.
   Check: the parts list from step 4 is all built (or the gaps written); the block-out film is in `show/`.

7. **Details and glow (builder).** Belly plates, scale plates, brow curls, whiskers, gems, each its own part. Glow on
   the palette's glow colours only (emissive in Blender, Neon in Roblox).
   Check: every SMALL part from step 4 is present.

8. **Check: one fix round, then stop (the builder films it; the user decides).** `render_sheet` at the model's
   height; compare with the concept view by view: silhouette and proportions (head size and height, leg length, arm
   reach), every listed part present and in its place, colours right, trims and collars visible from the front. Common
   traps: spikes on rings render as needles when their flat side faces the camera edge-on; a trim that sits only
   behind the neck vanishes from the front (bring its ends forward); a cape that is only a back panel disappears from
   the front (wrap it around the sides); short legs or a sunken head make it squat (check the crotch and chin heights
   against step 4's numbers); the back view goes dark without a back light. Fix everything in ONE round, render again,
   save, stop; write the rest as known limits. Then a turning film beside the concept; Claude is the second eye; the
   user gives the verdict.
   Check: the user's verdict is written in `BRIEF.md`.

9. **Rig and moves (builder).** Bones at the joints; each part rides one bone whole (rigid, no bending inside a
   part). Moves are keyed in Blender for this creature: an idle (breathing, sway, tufts and tail following) that loops
   without a jump, a walk or move cycle, and one attack or signature move; more if the user asks. A creature with an
   effect move gets a jaw (or hand) bone and a named socket for the effect (the rule above). Every move is filmed as
   if in the game: a plain grey baseplate, a game-height camera that follows, the move played two or three times.
   Check: the idle loops (first and last poses equal); no part leaves its bone or passes through another part in a way
   that reads on screen; the user has seen every move.

10. **Export (builder).** One .glb with the rig and moves: one mesh per part or per bone group, each under Roblox's
    20,000-triangle limit per mesh; flat colours as materials, no textures. Reopen it in a clean Blender scene to
    prove it loads.
    Check: `python <skill>/voxel_check.py --style <export.glb>` ends STYLE PASS. Importing into Roblox Studio is the
    user's own step, done only when they choose.

11. **Studify (builder).** Studify means only this: lay a stud texture over the finished model. Lay
    `studs/stud_mesh.png` (see `studs/README.md`) over every visible face, multiplied with the face's own flat colour,
    at one tile per 0.5 stud everywhere. Project it by world size from all six sides (Blender's Box projection or
    the same idea in a script), so a big part and a small part show the same stud size and no stud stretches. Use the
    studded model in every film from here on. Keep the plain export from step 10 as it is (it is what
    `voxel_check.py --style` checks); write the studded one beside it as `<name>-studs.glb`, its UVs laid the same way
    with `stud_mesh.png` as its colour picture, for a Roblox MeshPart whose Color is white.
    Check: a close frame shows square studs, all the same size, no stretching across curved or slanted parts, the
    part colours unchanged under them; glow parts stay plain glow. (`--style` on the studded file fails on purpose:
    it has a picture texture.)

## Starting the builder
The builder works in one run folder and nowhere else.

1. **The run folder** is the one from step 1. Everything the builder needs is in it: the brief, the prompt, the copy
   of this skill, the concept. Put nothing private in it, and nothing made by someone else that you may not share.
2. **The prompt file** (`PROMPT.md`, later `PROMPT-<next>.md`) says which steps to run and where to stop. Every prompt
   starts: "Read the SVG & 3D Design plugin's skill (svg-3d-design) first. Say in a few lines what it tells you to do
   for drawing and 3D work, follow it for all of this run's work, and in your report say where you used it." Every
   later prompt then adds: "Re-read BRIEF.md and show/NOTES.md before anything else." A long session forgets; the
   files are the memory.
3. **Start it on that folder**, for example with Codex (check the flags against `codex exec --help` for your version;
   the plugin can also be turned on in Codex's own settings):
   ```
   codex exec --json --skip-git-repo-check --cd <run folder> -m gpt-6.3-astra \
     -c model_reasoning_effort="high" -c sandbox_mode="workspace-write" -c approval_policy="never" \
     -c plugins."svg-3d-design@openai-curated-remote".enabled=true \
     -o <run folder>/last-main.md - < <run folder>/PROMPT.md > <run folder>/codex-main.jsonl
   ```
   The first line of the log names the session (`thread.started`); write its id into `BRIEF.md`. Later rounds resume
   the same session with `codex exec resume <id> ...` and the next prompt file, a new log name each time. If a resume
   fails, a fresh session on the same folder works, because the state is in files. During build steps you may turn
   picture making off if your Codex allows it (`--disable image_generation`), so a build cannot spend the picture
   allowance.
4. **What it may read: only the run folder.** Say so in `BRIEF.md`. A "workspace-write" sandbox stops it WRITING
   outside the folder, but on most setups it can still READ other folders. So staying in the folder is the brief's
   words plus your log check, not a wall.
5. **What leaves your PC**: every prompt, every file the builder reads and every picture it makes or looks at goes to
   its model provider (for Codex, OpenAI). Do not put anything in the run folder you would not send them.
6. **What it costs**: in our runs one builder command cost about 100,000 input tokens (most of it cached, the session
   is re-read each step) and 1,000 to 2,000 output tokens; a long build can run several hundred commands. Tell the
   user before starting and start only on their go.
7. **Check its log afterwards** (`codex-<tag>.jsonl`, one JSON event a line; the commands are items of type
   `command_execution`):
   - who built: every Blender command is the builder's, none is Claude's;
   - any path outside the run folder (other than the programs named in `BRIEF.md`), and any network connection it
     opened itself;
   - any install (`pip`, `npm`, a download);
   - that it read the plugin's skill, and its report says where it used it.
   Any path outside, connection or install: stop and tell the user before the next round. Then check its last
   message (`last-<tag>.md`) against the files: every picture, film and score it claims is there.

## Show as you go (`show/`)
The builder copies each ready batch into `show/NN-<what>/` with a `READY.txt` and carries on. Claude sends each batch
to the user as a labelled video (FFmpeg from the frames) and writes their notes word for word into `show/NOTES.md`,
which the builder reads between rounds. Claude is the second eye on each compare picture: a fault Claude sees goes
into `show/NOTES.md` as a note (what, which side, where), never as a fix.

## Done means
- The user judged the whole model and every move on films; the one fix round is done and its known limits written;
  the idle loops; the export reopens and `voxel_check.py --style` passes on the plain export.
- The builder built every part; Claude built none (the log shows who ran every Blender command).
- A run the user accepted end to end is added to this skill's Example section.

Report in this shape:
```
Creature: <name>   Builder: <model, effort, tool, plugin>   Conductor: Claude
Questions: <n> asked, <n> answered by the user
Size: <height> studs; palette <n> colours (<k> glow)
Views agree: front/back <overlap>, left/right <overlap>; rows that differ: <where, or none>
Parts: <n> (big <n>, medium <n>, small <n>); fix round: <what was fixed>; known limits: <what is still off>
Moves: <idle, move, attack...>, idle loops <yes/no>; effect sockets: <names, or none>
Export: <n> meshes, <t> triangles (largest mesh <t>); reopened <yes/no>; studded copy <yes/no>
Log check: <outside paths, connections, installs: none, or what>
User's verdict: <their words>
Open for the user: <what they must decide>
```

## Gotchas
- **A flat concept makes a flat build.** A 2D pixel-art concept on a dark backdrop led the build astray, and the
  build started before anyone had judged the concept. The concept must be a lit render of a finished 3D chunky model
  with layered detail, and no build starts before the user approves it.
- **A dramatic pose in the concept breaks the views.** A coiled pose came out different in every view, so no view
  could be measured against another. Draw a simple neutral pose turned like a turntable, side view first for long
  bodies; the coils come from the rig.
- **Simple is not stiff.** A dead-straight vertical body looked lifeless, and props under the feet (clouds) merged
  with the body so the tail seemed to grow out of them. Keep the natural line (a sloped back flowing into the tail,
  weight on bent legs); no props at all in the concept; the tail visibly grows from the spine.
- **True cubes are the wrong style.** A build of real unit cubes on a grid came out at over 118,000 triangles with
  its colours as picture textures, and it did not look like the simulator pets players know. Chunky named parts in
  flat colours did: the rebuild had fewer than a tenth of the triangles.
- **Effects baked into the mesh cannot be turned off.** A mouth modelled full of fire cannot close or animate. Model
  a plain closed mouth, give the jaw its own bone, and let the effect come out of a socket.
- **The plugin must be named in every prompt.** A builder left to itself writes its own Blender scripts and never
  opens the plugin's skill. Ask for it by name and check the log for it.
- **Claude never takes the builder's seat.** A conductor that "just fixes one thing" leaves a model nobody can
  rebuild from the run's own files, and the log no longer shows who made what.
- **Keep the best and stop.** Round after round of fixes rarely beats one careful round; extra rounds tend to break
  what was right. One fix round, then known limits.
- **Compare only where the concept agrees with itself.** If the front and back disagree, no build can match both;
  measure only the views and spots that agree, and write down the rest.
- **Keep a picture reserve.** Do not spend the whole picture allowance on the first views; one redraw left in reserve
  keeps one bad view from blocking every other step.
- **Every colour is a hex sampled from its own part of the concept**, never an invented "close enough" colour.

## Example
Two runs, December 2026, both built by GPT-6.3 Astra (high effort) in Codex with the SVG & 3D Design plugin, with
Claude conducting.

- **A storm dragon boss, from an idea.** 156 parts, 21 colours and 17,384 triangles, about 18 studs tall, rigged
  with 30 bones, with an idle, a walk, a jaw opening and a fireball move (the fire is a separate effect from a
  `MouthFire` socket), and a studded copy.
- **A phone snail pet, from an idea.** One build and one polish pass: 126 parts, 24 colours (one glowing) and 9,572
  triangles, about 5 studs tall, with an idle, a follow move and a signature trick.

Both plain exports pass `voxel_check.py --style`.

## Known limits
- One fix round, then stop. What is still off after it is written down, not chased.
- The moves are made per creature, keyed by hand in Blender. There is no shared move library for creatures.
- The check bars (60 to 160 parts, 4 to 32 colours, a 0.85 overlap for the views) are starting points. Change them
  for your style and say so in the report.
- `views_agree.py` compares outlines only, and a dark ground shadow or a label touching the creature counts as body.
- An effect socket's direction changes axis on export (Blender is Z up, glTF is Y up). Check it when you first
  attach an effect in Roblox.
- Gameplay (following, attacking, AI) and importing into Roblox Studio are not this skill's job.
