---
name: character-from-drawings
description: Turns one character concept (a picture or a video) into a blocky Roblox avatar, R15 and R6, part by part, the way Roblox itself builds avatars. Use when the user says "make this character into a model", "build them from the drawings", "character from drawings", "run the character skill", or brings character art for a blocky Roblox avatar. Not for props, vehicles, non-humanoid creatures or realistic characters; for chunky creatures use voxel-from-drawings.
calls: builder-run, concept-views, model-check, detail-polish, uv-paint, rig-and-moves, roblox-export, studify
---

# Character from drawings

One concept in, a Roblox character out. Roblox already builds every avatar from parts on joints, so this skill
does the same: it splits the character into Roblox's parts, gives every part its own concept sheet, builds and
checks each part alone, puts them together on Roblox's joints, paints each part from its own sheet, and plays
animations on the result. Everything is built by script from numbers, so a fix is a change to a number and every
version can be rebuilt and filmed again.

This skill holds what is the character's own: the Roblox look, the part map, the sizes and the build. The
processes it shares with other making skills are skills of their own, and each is one step here: "Run `<skill>`
with ...". Install them beside this one (the `calls:` line above names them).

Fits: any character meant to be a blocky Roblox avatar (a person, a kid, a robot, a knight, a mascot, a humanoid
creature) in any outfit. Parts a character does not have (hair, muscles, a hat, a cape) are skipped and written so.

## Who does what
A builder agent draws, measures and builds everything. You, the assistant reading this, set up the run, carry notes
between the builder and the user, re-run the checks and keep the record; you never build. The user judges. The
full division, and how to start the builder, is `builder-run`'s.

## Rules that always hold
The character's own:
- **It comes out looking like the concept, in "enhanced blockiness"** [prose; steps 5, 7 and 10]: still Roblox
  blocky, still 3D, never perfectly either. Body blocks keep their box shape (square ends and joints, small rounded
  edges) with any muscles carved and padded on top; clothes, armour, hair, hats and props are real 3D shells at the
  concept's size and place; everything small is painted. A style table's numbers never overrule the concept. See
  [roblox style](references/roblox-style.md) and [body styles](references/body-styles.md).
- **Every body part gets its own sheet: front, back, both sides** [prose; step 5], drawn new before that part is
  built, never traced crops passed off as drawings.
- **Real Roblox proportions win over the drawing's** [enforced by rig-and-moves' `rig_points.py`]: the drawing
  gives the look; Roblox gives the sizes.
- **Where blocks meet stays flat** [enforced by `body_style.py --contact`]: only the joint ends (shoulder, elbow,
  hip, knee, ankle, neck) and, on a side face, just the patch a neighbour touches. Every other part of every face
  is free and carries the pads.
- **Clothing is split across the body parts it covers** [prose; the part map]: cloth that crosses a joint is split
  at the joint, one piece per part it lies on, each owned by that part. Garments wrap the intact block; they never
  replace it.
- **Attached pieces get their own size and place** [enforced by model-check's `place_check.py`], measured on the
  concept, never the owner part's size copied.
- **Each new part matches one you already approved** [prose; a partial run's `fixed/`]: a new part is built against
  the approved parts it touches, never redrawn from scratch.
- **Finished means every bar passed, not every step visited** [prose]: an open item makes the run FAIL, and the
  report says so on its first line. An open item never blocks the rest: the run carries on through every later part
  and step, so the report shows the whole character with its open items.
- **Keep every version** [prose] and what the user said about it.

The shared ones, held by the skills that run them:
- **Read the 3D plugin's instructions before building, every time** [prose; held by `builder-run`].
- **One view per picture; four sides only, scored only where the concept agrees with itself** [prose; held by
  `concept-views`].
- **Keep the best, one change a round, stop** [prose; held by `model-check`].
- **Test every version with your real animations; R15 and R6, always both** [prose; held by `rig-and-moves`].
- **The shape follows the drawing, never the moves** [prose; held by `rig-and-moves`].
- **The user sees videos, never stills; one heavy job at a time** [prose; held by `builder-run`].

## Before you start
- The concept (one picture or one video) and the user's brief. Check: you have it, and the changes the user allows
  are written down.
- The picture allowance: **100 pictures a run** unless the user gives another number. A character with about 13
  parts and pieces needs about 70 first tries (4 whole views, then 5 views each). Split it before the first
  picture: at most 75% for first tries and their retries, the rest held back for redraws the build sends back.
  Check: `inventory.json` keeps the count and both shares.
- A triangle budget for the whole character if the user wants one (none by default). Roblox's per-mesh limit always
  applies (`roblox-export`).

## Steps
Copy this checklist and tick it as you go. Each "Run" step is done when that skill's Done means pass. `<skill>` is
this skill's folder; `<skills>` is the folder that holds it and the other skills.

1. **Start the run.** Run `builder-run` with: this skill; the character's concept; the rules above for the brief;
   the picture allowance; for a partial run, the approved model for `fixed/` (the model, `sizes.json`,
   `inventory.json`, its rig script, and the sheets of the parts the new part touches).

2. **The brief (the builder).** After the questions, the builder writes `brief.md`: who the character is in 10
   lines; the features it is recognised by; the allowed changes; which detail is shape and which is paint
   ([roblox style](references/roblox-style.md)); the frame's six Roblox body scales and each region's style row
   from [body styles](references/body-styles.md) (or a custom row).
   Check: every region has its style row; the features and the allowed changes are written.

3. **The whole character, four views.** Run `concept-views` with: the concept, the whole model only, this skill's
   look (the rules above) and a plain standing pose. Its palette gives a hex for EVERY material the concept shows
   (skin, each cloth, leather, metal, hair). As soon as the views pass, the user is sent them and the run goes on.

4. **The part map (the builder).** Write `inventory.json`: R15's 15 parts (Head, UpperTorso, LowerTorso, and each
   UpperArm, LowerArm, Hand, UpperLeg, LowerLeg, Foot), then every attached piece (blank head, face print, hair,
   each garment piece, each accessory). Each entry: the part it attaches to; its Roblox size
   (`python <skills>/rig-and-moves/scripts/rig_points.py R15`, a body part) or its OWN size and place measured on
   the concept's whole views (an attached piece: width, height and depth in studs, where it sits on its owner, and
   what it rests on or hangs from); its contact areas (its joint ends, and each patch of a side face a neighbour
   touches at rest, by direction and span of its height: the left upper arm's shoulder and underarm is
   `-X:0-0.35`; `python <skill>/scripts/contact_edges.py -X:0-0.35` names the edge it makes in each view); its
   sheet's file; its material hex; and its forms, each with its size and tier (shape, relief or paint). A left and
   right pair shares one sheet and is mirrored, unless the concept differs by side. Every cloth piece that crosses
   a joint is split at it. R6 uses the same sheets: its arm is the upper arm, lower arm and hand seen as one block;
   the same for the leg and torso.
   Check: every attached piece has its own size and place from the concept; every form has its tier; every
   mirrored pair, one-sided detail and cloth split is marked.

5. **A sheet for every part.** Run `concept-views` again with: part sheets on, for every entry in the part map, at
   Roblox proportions and in the Roblox look. The character's own additions: a printed face is three entries (the
   blank head, the hair and the face print; features go on a flat print, never on the head's shape); body parts
   start cut from the concept's own views, then cleaned and filled where the concept hides them; arm, leg and torso
   prompts name the contact areas in every view ("the joint ends top and bottom stay flat; the top third of the
   image-left edge, where it meets the torso, stays straight; the muscle pads everywhere else"), because a part
   drawn alone cannot see its neighbour. Hair is drawn in step 8, by `detail-polish`.
   Check (besides concept-views'): for body blocks, `python <skill>/scripts/body_style.py <view> --contact <spec>`
   PASSES (the spec `contact_edges.py` printed), and its round and swell land near the same tool's numbers on the
   concept's crop at the same angle (never lower a number by flattening pads the concept shows). No part is built
   without its sheet. The user is sent the sheets the moment they pass, with each region's style row named, and
   the run goes on; their answer goes into `brief.md` and the parts it touches are redone.

6. **Sizes, at one scale (the builder).** Register each view to the head and neck joint, one uniform scale per
   view, fixed across revisions; turn head units into studs from the rig's head; snap every body part to its R15
   and R6 size.
   Check: `sizes.json` gives every number its picture and transform; hidden sizes are marked estimates; every
   sheet's heights PASS (concept-views' heights check).

7. **Build each part alone (the builder).** In Blender, by script, the plugin's way, one build script for the run,
   every size a number: silhouette and proportions first, then real depth; body blocks stay Roblox boxes; garments
   wrap the intact blocks with real thickness. Bevel and unwrap every piece. Each piece carries a custom property
   `limb` naming its owner part. Each part is judged by running `model-check` in rounds mode against its own sheet
   (5 rounds at most), before the next part starts. Hair, muscles and the pieces the character is known by are left
   at a clean big-form stage here.
   Check: every part has its overlay and its kept round. If raising one view's match keeps lowering another's, two
   views cannot both be true: send the part back to step 5 to redraw the wrong one, then resume.

8. **Polish the details.** Run `detail-polish` with: the built model, its sheets and views, the part map and
   sizes, [roblox style](references/roblox-style.md) as the style page, and which of hair, muscles and small
   details this character has.

9. **Rig and moves.** Run `rig-and-moves` with: R15 and R6; the model's parts and `sizes.json`; your own
   animations (at least a run, a jump, a wave, a punch and a dance).

10. **Check the whole.** Run `model-check` on the whole character, with this skill's list: the four sides against
    the concept views; every attached piece's size and place (`place_check.py`); each named feature; a clay turn;
    and the character beside a default Roblox avatar at play size.
    Check (besides model-check's): it reads as a Roblox avatar; every piece passes the
    [roblox style](references/roblox-style.md) checks and the play-size test at 120 pixels tall; nothing the
    concept rests on the body stands off it (at most 0.05 studs).

11. **Paint (the builder).** Unwrap every piece and give each mesh its own picture. Write the texture key from the
    part map's material hexes, one slot per material. Then run `uv-paint` with: each rig's built file and its plain
    saved copy; each part's own sheet as the concept its paint must match; the texture key; and the sheets, one
    each for the body blocks, the garments and the hair, with the head and the hands as close-up sheets.
    This skill's own rules for it: the hair keeps the strand lines and shading it passed step 8 with; a garment is
    painted on its own piece, never onto the block under it; the face stays a flat print unless the user asks
    otherwise; glow uses a material Roblox can show (Neon, or a picture that lights itself). Never project the
    drawing's colours straight onto the model: its highlights bake in and the front crumples.
    Check (besides uv-paint's): the painted turn still matches the concept's overlays; still Roblox blocky beside
    the default avatar.

12. **Export.** Run `roblox-export` with: R15 and R6, one mesh per body part with its picture attached, attached
    pieces as their own meshes. Studio only with the user's yes.

13. **Studs (only when the user asks for them).** Run `studify` on the finished character.

## Done means
- Every bar in the steps passed; anything open got its rounds first, and an open item makes the report's first
  line FAIL.
- Every part had its own sheet and its own check before assembly; R15 and R6 from one size table; it reads as a
  Roblox avatar beside a default one; the moves played on both rigs; painted; both exports reopened with every mesh
  under the limit; the user has seen the films; nothing uploaded without their yes.
- The builder built every part; you built none (the log shows who ran every Blender command).

Report in this shape, the called skills' lines under this skill's own:
```
PASS | FAIL (<open items>)
Character: <name>
Pictures: <n> of <allowance> (<whole views> + <part sheets for n parts> + <redraws> of <reserve>)
Sizes: head <h> studs, height <r15> / <r6> studs (sizes.json)
<builder-run's lines>
<concept-views' lines>
<model-check's lines>
<detail-polish's lines>
<rig-and-moves' lines>
<uv-paint's lines>
<roblox-export's line>
Open for the user: <their verdict, the upload, anything they must decide>
```

## Gotchas
- A first arm sheet had full muscles inside each face and a perfectly straight rectangle for an outline, and
  passed, because a style row said "box outline kept" -> carve and pad; a table's numbers never overrule the
  concept; each body sheet is judged beside the concept's crop on its silhouette too.
- A padded upper arm was drawn with the side that touches the torso padded in one view, because a part drawn alone
  cannot see its neighbour -> contact areas in the part map, named in every prompt, checked with
  `body_style.py --contact`. Only the touching patch is flat, never the whole inner face.
- A builder redrew one arm view chasing a corner number and got there by flattening the pads -> each angle's
  numbers come from the concept's own crop at that angle; never lower a number by flattening pads.
- A hat copied its owner part's size, came out too small and hung off the back -> each attached piece's own size
  and place from the concept, checked by `place_check.py`.
- A drawing's head measured 1.9 studs -> Roblox's sizes win: it became Roblox's 1.16 to 1.25.
- Builders drew few or no part sheets when sheets were optional -> the sheet gates the build: no part is built
  without its sheet.
- New cloth broke through the body, and a front view hid a thin lapel -> fit every garment around the intact block
  and check it in profile.
- Projecting the drawing's colours onto an approximate surface baked its highlights in -> paint through UVs from
  the part's own sheet.

## Example
The character shown in our video, run end to end by GPT-6.3 Astra in Codex with the SVG & 3D Design plugin: a
muscular blocky avatar with stylised hair, clothes and two attached accessories.
- **Pictures:** 22 part sheets from the 100-picture allowance; the four whole views were the user's own.
- **Build:** R15 and R6 built from the same parts, assembled, UV painted (each mesh its own 1024 picture), exported
  and reopened in Blender.
- **Hair:** its sheet drawn on the blank head and built lock by lock in 5 rounds.
- **Moves:** 5 moves played on both rigs, with arm contacts handed to the animation side.

## Limits and hand-offs
- **Paint:** the method, its tools and its checks are `uv-paint`. Its last step runs after `roblox-export`, on the
  exported files.
- **Animations:** none ship here; play your own on both rigs. Fitting moves to a character's shape is the animation
  side's job.
- **Optimizing:** no optimizer ships here. Baking detail onto a light mesh is left to you.
- **Studio:** importing, testing and uploading are done by the user in Roblox Studio.
- **Bars:** the bars point; the user's eye decides.
- **Builder:** built and run with GPT-6.3 Astra in Codex. Another agent that runs Blender scripts and looks at
  pictures can be swapped in.
