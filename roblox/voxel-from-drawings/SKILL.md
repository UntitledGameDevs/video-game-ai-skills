---
name: voxel-from-drawings
description: Turns one idea or drawing into a finished, rigged and animated chunky creature of any kind (boss, monster, pet, caster, flyer, beast) in the style of the pets in popular Roblox simulator games. Use when the user says "make a voxel model", "voxel boss", "voxel pet", "voxel creature", "simulator pet", "build this in voxels", or brings an idea or drawing for a chunky, toy-like Roblox creature. Not for Roblox R15 or R6 avatars, props or buildings.
calls: builder-run, concept-views, model-check, rig-and-moves, roblox-export, studify
---

# Voxel creature from one idea

One idea (a sentence) or one drawing goes in. Out comes a chunky, toy-like creature like the chunky pets of popular
Roblox simulator games. It is built in Blender from 60 to 160 named chunky parts (faceted blocks, tubes, rings and
blades), each one flat colour, rigged with its own bones, and filmed moving as it would in a game. It is not a
Roblox avatar: no R15 or R6, any body shape at all.

"Voxel" here is a STYLE, not a grid. A build made of true unit cubes looks clever but reads as a noisy jumble, and
it is not the look players know. The bar is the chunky pets of popular Roblox simulator games (a stag, an ice
dragon, a tiger, a fox spirit, a phoenix, a gorilla king): low-poly, chunky, faceted, solid colours, crisp edges,
toy proportions.

This skill holds what is the creature's own: the chunky style and the build. The processes it shares with other
making skills are skills of their own, and each is one step here: "Run `<skill>` with ...". Install them beside
this one (the `calls:` line above names them).

## Which models it fits
Any creature or character in this style: a humanoid boss, a robed or floating caster, a four-legged pet or monster,
a flyer, a serpent, a blob. Every model is made the same way from its own concept; nothing in the steps belongs to
one model. Pieces a model does not have (wings, a tail, floating orbs) are skipped and written so. Not for Roblox
avatars on R15 or R6, props, buildings or terrain.

## Who does what
A builder agent draws, builds, rigs and films everything. You, the assistant reading this, set up the run, relay
and check, and never build. The user judges. The full division, and how to start the builder, is `builder-run`'s.

## Rules that always hold
The creature's own:
- **The chunky style, never a cube grid** [enforced by `voxel_check.py --style`]: 60 to 160 parts, each named for
  what it is (Torso, Thigh_L, Horn_R, Claw_L_2, ManeTuft_5). Each part is a simple chunky solid: a tapered block, a
  faceted tube of 8 to 10 sides, a square-section ring, a pointed blade or spike, a curved sheet with thickness.
  Round forms (heads, chests, limbs) are faceted lofts: they read round from every side, with visible flat facets.
  Parts may tilt and turn to follow the form; joints overlap a little so nothing gaps. NEVER a grid of unit cubes
  (curves turn to staircases and the body to a noisy jumble) and never smooth subdivided blobs.
- **Flat colours, one material per colour** [enforced by `voxel_check.py --style`]: 4 to 32 colours from the
  concept, no picture textures, no noise, no bump, no random light and dark patches. Light and shadow do the
  shading.
- **Detail is real geometry** [prose; step 5's check]: brows, fangs, claws, toes, belly plates, scales as a few big
  layered plates, gems: each its own part. Fur, manes, feathers and flames are a few BIG jagged pointed tufts at
  the edges of forms (shoulders, elbows, wrists, ankles, neck), never noise everywhere. If a detail cannot be named
  as a part, it is not needed.
- **The concept is a render of a finished chunky model, never pixel art** [prose; step 2's check]: drawn in the
  style above, every face lit, on a plain light grey studio backdrop, glow used sparingly. It must look like a pet
  or boss from a top Roblox simulator game. A flat 2D pixel-art drawing, or a body made of thousands of small
  cubes, is rejected on sight.
- **Big read first** [prose]: it must read as what it is from far away at play size (a small thumbnail of the
  front view) before any small detail is placed.
- **The user approves the views before any build starts** [prose; step 2's check].

The shared ones, held by the skills that run them:
- **Read the 3D plugin's instructions before building, every time** [prose; held by `builder-run`].
- **One view per picture, in a simple neutral pose; four sides only, where the concept agrees with itself**
  [prose; held by `concept-views`].
- **One fix round, then stop** [prose; held by `model-check`]. What is still off is written as known limits. The
  user's notes start the next round.
- **Moving parts are separate, and effects are separate from the model** [prose; held by `rig-and-moves`].
- **The user sees videos, never stills; one heavy job at a time** [prose; held by `builder-run`].

## Steps
Copy this checklist and tick it as you go. Each "Run" step is done when that skill's Done means pass. `<skill>` is
this skill's folder.

1. **Start the run.** Run `builder-run` with: this skill; the user's idea or drawing; the rules above for the
   brief; the picture allowance. This skill's additions to the questions: when the run starts from an idea,
   question 1 is the idea itself (three ideas, each a name and two lines); and the builder states the size it
   proposes in studs (a boss about 12 to 20, a pet about 2 to 5).

2. **Concept and sheet read.** Run `concept-views` with: the idea or drawing; the whole model only (no part
   sheets); the look in the rules above (a lit render of a finished chunky model on a plain light grey studio
   backdrop); the outline check for step 2 of that skill; the size. Its parts list is sorted BIG (the body masses
   that make the silhouette), MEDIUM (limbs, tail segments, mane blocks, horns), SMALL (fingers, claws, toes, eyes,
   fangs, brows, spikes, tufts).
   Check (besides concept-views'): every view is a lit render of chunky faceted parts in flat colours, not a flat
   drawing or a cube mass; the parts list has 60 to 160 parts; the user has APPROVED the views before any build
   starts.

3. **The builder's own kit.** Write `kit.py`, the builder's own small set of Blender helpers: set up the scene and
   the model's root; add a palette colour as one flat material; a tapered block; a faceted loft from cross sections
   (for torso, neck, limbs, head); a faceted tube; a square-section ring; a blade or spike; a curved sheet with
   thickness and a trim strip; a gem; mirror a part left and right; a studio (key, fill and back light, grey
   floor); and `render_sheet`, which renders the front, left side, back, right side and three-quarter views at the
   same scale plus one side-by-side picture, on concept-views' locked cameras. With Blender's Z up and the model
   facing -Y, the camera sits at `target + distance * (sin(yaw), -cos(yaw), 0)` pointing back at the target: yaw 0
   is the front, 90 the creature's left side, 180 the back, 270 its right side.
   Check: a test part of each kind renders; the kit and its test picture are in `show/03-kit/`.

4. **Build, big to medium to small (the builder, by the plugin's method).** The model faces the camera's front;
   paired parts are mirrored. BIG first: torso, hips, neck and head as lofts (the torso 5 or 6 sections, swelling
   at the chest and narrowing at the waist), then the block-out is filmed turning beside the concept. MEDIUM: each
   limb segment its own loft, joints overlapping slightly; the tail as a chain of tapering segments; horns, mane
   blocks. SMALL: hands and feet as a block each with separate finger and toe blocks set a little forward; claws
   and fangs as blades; the FACE gets the most detail (it is what players look at): brow ridges angled for
   expression, the muzzle, eyes that glow, the mouth, fangs. Fur and manes as a few big jagged tufts at the edges.
   Save the .blend after each.
   Check: the parts list from step 2 is all built (or the gaps written); the block-out film is in `show/`.

5. **Details and glow (the builder).** Belly plates, scale plates, brow curls, whiskers, gems, each its own part.
   Glow on the palette's glow colours only (emissive in Blender, Neon in Roblox).
   Check: every SMALL part from step 2 is present.

6. **The polish pass.** Run `model-check` in one-fix-round mode with: the build, the views and `sheet-read.md`,
   and this skill's list: trims and collars visible from the front, and that skill's common traps for chunky
   builds. One round, then stop; the rest is written as known limits; the user gives the verdict from the turning
   film.

7. **Rig and moves.** Run `rig-and-moves` with: own bones; the model; an idle, a walk or move cycle and one attack
   or signature move (more if the user asks); the moving parts and effect sockets the concept names.

8. **Export.** Run `roblox-export` with: own bones; one mesh per part or per bone group; flat colours as
   materials, no textures.
   Check (besides roblox-export's): `python <skill>/scripts/voxel_check.py --style <export.glb>` ends STYLE PASS.

9. **Studs.** Run `studify` on the finished model. Use the studded model in every film from here on.

## Done means
- The user judged the whole model and every move on films; the one fix round is done and its known limits
  written; the idle loops; the export reopens, and `voxel_check.py --style` passes on the plain export.
- The builder built every part; you built none (the log shows who ran every Blender command).

Report in this shape, the called skills' lines under this skill's own:
```
Creature: <name>
Size: <height> studs
Parts: <n> (big <n>, medium <n>, small <n>); style check <STYLE PASS / what failed>
<builder-run's lines>
<concept-views' lines>
<model-check's lines>
<rig-and-moves' lines>
<roblox-export's line>
<studify's line>
Open for the user: <what they must decide>
```

## Gotchas
- **A flat concept makes a flat build.** A 2D pixel-art concept on a dark backdrop led the build astray, and the
  build started before anyone had judged the concept. The concept must be a lit render of a finished 3D chunky
  model with layered detail, and no build starts before the user approves it.
- **Simple is not stiff.** A dead-straight vertical body looked lifeless, and props under the feet (clouds) merged
  with the body so the tail seemed to grow out of them. Keep the natural line (a sloped back flowing into the tail,
  weight on bent legs); no props at all in the concept; the tail visibly grows from the spine.
- **True cubes are the wrong style.** A build of real unit cubes on a grid came out at over 118,000 triangles with
  its colours as picture textures, and it did not look like the simulator pets players know. Chunky named parts in
  flat colours did: the rebuild had fewer than a tenth of the triangles.
- **The style check runs on the plain export.** The studded copy has a picture texture, so `--style` fails on it on
  purpose.

## Example
Two creatures, both built by GPT-6.3 Astra (high effort) in Codex with the SVG & 3D Design plugin, with Claude
conducting.

- **A storm dragon boss, from an idea.** 156 parts, 21 colours and 17,384 triangles, about 18 studs tall, rigged
  with 30 bones, with an idle, a walk, a jaw opening and a fireball move (the fire is a separate effect from a
  `MouthFire` socket), and a studded copy.
- **A phone snail pet, from an idea.** One build and one polish pass: 126 parts, 24 colours (one glowing) and 9,572
  triangles, about 5 studs tall, with an idle, a follow move and a signature trick.

Both plain exports pass `voxel_check.py --style`.

## Limits and hand-offs
- The check bars (60 to 160 parts, 4 to 32 colours) are starting points. Change them for your style and say so in
  the report.
- The moves are made per creature, keyed in Blender. There is no shared move library for creatures.
- Gameplay (following, attacking, AI) and importing into Roblox Studio are not this skill's job.
