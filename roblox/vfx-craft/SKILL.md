---
name: vfx-craft
description: Makes any effect look good in any style, from real 3D meshes that wear their own pictures, checked from every side against a drawing of the moment. Use when the user says "make a vfx", "make an effect for", "remake this effect", "concept to vfx", "make this vfx look good", "it looks flat", "too much 2d", "make the impact hit harder". Not for deciding what the effect is.
license: MIT with the Commons Clause (see LICENSE in the repo root)
---

# Make an effect look good

An effect that holds up paused on any frame and moving at full speed: real 3D masses with depth, each colour its own shape, every part
on its own clock, and checked against a drawing of the moment from the same camera.

**This is the only skill for how an effect is built.** Any effect, any project, follows these steps. A project's own tools and commands sit
in its project note (see Before you start). If a note, a tool or an older page disagrees with this skill on how an effect is built, this
skill wins; the person's own words and a project's rule sheet always stand. A game's own skill for what goes around an effect (its card, body,
camera, sound) still runs, and points here for the effect itself.

**What this skill is not:** it does not choose the effect, its story, its style or its colours. Those come from the person, the prompt or
a style palette. This skill is the craft that makes whatever was chosen look good. For a whole move, that craft includes how
it is staged and paced (`references/stage-and-frame.md`); what the move is stays the person's.

**The picture:** a cook's method, not a menu. The menu (what the effect is) changes every time; the method (prepare, block in, layer,
time, taste against the photo) does not.

## Rules that always hold
- **Everything is a 3D mesh wearing a picture.** Smoke, fire, liquid, clouds, glows, beams,
  rings, bursts, dust, seals, stars, sparks, flecks and speed lines alike. No flat card, no sheet
  turned to the camera, no particle picture standing in for a mass, however soft or quick it would be. The only flat
  things: a full-screen impact frame, words on screen, a faint far background. [enforced by the project's recipe checker where it has one;
  prose elsewhere]
- **If a look seems impossible in 3D, stop and say so.** Never swap in a flat one quietly. [prose]
- **Every shape wears a real picture, HD, made for its job.** No plain colour, no speckle, no hair-thin streaks, and never one picture on
  everything. [prose]
- **Read this file before each round,** not once a project. Before building a shape, name the step you are on. [prose]
- **The checks run during the build, every round, and the fails are shown.** An unfilled row is a fail, never "for the end". [prose]
- **No step is skipped, and every step leaves its proof:** the picture or list its Check names. No full film while a step
  has none. [enforced by the project's own step tool where it has one; prose elsewhere]
- **Say what was not checked.** Never call a round better without naming what still fails. [prose]

## Before you start
- The effect asked for, in the person's words, and any reference. Check: quoted in the notes.
- The project's own note for this skill, if there is one (`plan/vfx-notes.md` or the like): its tools and commands. Check: you can name
  the tool that builds, the one that films and the one that checks.
- [Stage and frame](references/stage-and-frame.md): the whole picture before any piece (idea and pace, light and dark,
  shape, story and time, the drawn frame, the victim, the camera). Check: for a whole move, each beat is written as one
  verb with its "because", and the camera of every shot is chosen with a reason, before any art.
- [Advice for each kind of effect](references/kinds.md): the rows for the kinds this effect holds. Check: named.
- [Pictures on meshes](references/pictures.md) before making or choosing a picture. For Roblox: [the Roblox port](references/roblox.md).
- The tools. Check: each one answers, or its line here is followed.
  - **A picture tool** (your assistant's picture tool, if it has one) draws the concepts of step A1 and the pictures the meshes wear.
    Without it: ask the person for a concept and for pictures they have the right to use, and name the pictures that are still missing.
  - **A 3D program** (such as Blender 5) builds the closed shapes, bakes them and renders the grey sheets. Without it: build the shapes
    from the engine's own parts at play time, and list the steps that could not run under what was not checked.
  - **A film tool** (such as ffmpeg) cuts a film into frames, lays two films side by side and gives the per-frame numbers of step C2.
    Without it: capture the raw pictures frame by frame in the engine and compare those, and list every number you could not measure
    under what was not checked.
  - **Roblox Studio**, for Roblox work only, reached through Roblox Studio's own MCP server. Use `roblox-studio` for every Studio step:
    opening the place, playing, pictures and recording. Without the connection: the person runs the Studio steps and sends the pictures
    back.

## Steps

In order, none skipped; a skipped step is written down with why. Deliver one working effect at a time.

### A. Establish the action, before anything is built
1. **A concept per key moment.** Look first for a chosen picture, an approved style picture and an earlier take. None: ask for one, or offer
   to draw it (a sketch is enough; say the cost first, and ask before anything private leaves the person's computer,
   and never where the project's rule sheet forbids it). Give the approved style picture
   as the style reference. Have the picture tool draw each key moment (charge, peak, impact, release) as an EDIT of a real frame
   from the effect's own camera at that second, so the ground plan, scale and framing are true. The prompt names: the phase, the camera,
   a size cue, where the light comes from, the horizon, the materials, the gaps, and how the floor answers. No logos, text or interface, no gore.
   Keep the chosen picture with its prompt. Ask for another angle only where one is unclear. Several helpers, one picture tool: one
   queue, one picture at a time (all at once broke a first launch).
   Check: a concept picture per key moment, saved with its prompt, drawn over a frame from the effect's camera.
2. **Read the action's definition:** where it starts, its axis, what it is attached to, its path, reach, length, impact, recovery, the
   point of view, and what the viewer must still see. If the design and the code disagree, say which one this follows.
   Check: the definition written down in one list, with any design-vs-code difference named.
3. **Study the earlier versions and the references:** their motion, what each layer did, their mistakes. Structure and feel only, never
   their pictures.
   Check: a short note per earlier version: what each layer did and what failed.
4. **The motion brief, one plain paragraph:** what the eye tracks from the first second to the last, which big shape passes in front of
   which small one, where a gap must stay open, and the instant it all comes apart and into what. Mark on the concept: the camera, two landmarks, the colour regions, the empty
   space. Say which depth was guessed. Name the ONE biggest moment and its second, the build-up the viewer sees coming (one to two
   seconds, each jolt harder and sooner than the last) and the stop just before it: nothing before it may strike as hard. Give every
   colour one job and the first second it may show; where the story allows, keep one colour back until the biggest moment.
   Then the continuity list, before any art. Every person and every big thing gets one line: one object, in one place and one
   pose at a time, for the whole move. Each change of place, pose or presence names the cause the viewer sees. Step through the
   whole move in time against the list, not moment by moment. Nothing is exchanged inside a shot: no second set, no stand-in for
   a person, not even behind something that passes the lens.
   For a whole move, then draw the board: one rough picture a beat, in order, one line under each (who is where, what moves,
   along which road, what breaks), with the in-between of every big thing that travels. Show it to the person before B begins,
   and again for each beat changed later; nothing of that beat is built before the answer. It asks about the story, not the
   build.
   Check: the paragraph exists, names the biggest moment's second and each colour's job, and the concept is marked with the camera,
   two landmarks, colour regions and empty space. The continuity list has a line for every person and big thing, each change
   with its cause. For a whole move, the board was shown and the answer is quoted.
5. **List every layer of every key moment, before anything is built.** For each kind (main mass, second shapes, inner
   light, edge light, dark partners, what flies off in three sizes, air, dust, floor breaking, floor light, sky and world,
   the whole picture, near the lens, figures, camera, accent, first sign, what is left behind) write what it is, the second
   it is born and the second it is gone, or "none" and why. Layers are read frame by frame from finished films of that
   kind, never guessed: what each layer does and when, never its pictures, meshes or design.
   Check: the list exists, no kind is unanswered, and each layer has a birth and an end.

### B. Build
1. **A new version every time,** kept apart from the old, with seeds and timings fixed so it can be made again.
   Check: the earlier version's files and film still open; the new one rebuilds the same from its seed.
2. **Depth first, grey and ugly.** Block every mass as a closed 3D shape, its motion and its outline, from the chosen camera, in plain grey
   lit once. Look at it from the front, the side, behind, above and floor level, at several moments, before any colour. Film the grey
   version and hold it beside each concept at the same second, BEFORE any detail; add the view from the caster's eyes. A paper-thin part
   is fixed in the SHAPE. Every NEW shape added in a later round goes through this step too. Before a shape is begun, write one
   line: what solid body is this in the drawing? Light the grey view evenly from all round: lit only from above, the underside of a
   big ball is one flat shadow. A column that looks joined from the lens can be loose balls from the side; the five sides catch it.
   A key moment's own drawing may guide a shape: trace it on the drawing, push it out along the lens's rays, give it real thickness,
   check the other sides. That shapes the ONE object, where it stands, for the whole move. Never a second copy made for one shot and
   put in its place: if one object cannot read from two spots, change the object or the shot. No paint on any shape, in a film
   of any length, until it is right in grey three ways: from five sides, from the lens beside its drawing, and in motion.
   Check: a grey sheet from five sides at several moments, read and shown, a grey film beside each concept, and one line per
   shape naming its solid body.
3. **Separate the jobs, in space and in time:** the outer colour mass, the inner shapes, the highlights, what flies off, what touches the
   floor. Each colour is its own whole, tapered shape (a dark outer mass, a lighter inner shape set off-centre so it breaks through, broken
   bright crest pieces on top), never a band painted across one shape. Open uneven gaps. A few strong groups of light and dark, one
   clear direction. Hard cuts for colour; see-through for water, glass, smoke edges and light, on a mesh with real depth (a part at 2% see-through gets a soft edge);
   light only where something gives light.
   **Avoid:** colour bands for their own sake, soft rectangular edges, an outline because "effects have outlines", full glow on everything.
   Check: each colour is its own mesh in the file; no shape carries a painted band.
4. **Pictures matched to jobs.** Every mass and every accent is 3D and wears its own picture (how to make, choose and place one:
   [references/pictures.md](references/pictures.md)): its pixels a frame at least its size on screen at the closest shot. Check each picture's channels, which way is up, colour space and padding before it goes on; after the build, check on the
   finished effect that each mesh really wears the picture meant for it. Draw new pictures for motion that is missing. A concept painting
   is never laid on the effect itself. Write down where each picture came from. A new piece that several effects will share is
   counted for sharpness at its closest use before it goes into a move. Early, before a whole set is painted, put ONE
   plain painted piece under the scene's real lamps and look at it there.
   Check: a list of every mesh with its picture; no flat card in it; every picture at least 1 to 1 on screen. Sharp by number is
   not enough: open a still and see that the painting shows.
5. **Animate.** Shape AND topology change every frame (holes open, pieces split). Separate clocks for the mass, the cuts, the sparks and
   the pressure. Light lasts 1 to 3 frames at 60 a second, locally. The floor stays steady. With the camera locked, the power must still
   visibly move. Dust and pieces only where the force reaches. A new drawing EVERY frame, 60 a second, for big shapes
   and small ones; slower only where a measured device cannot take it, and said. On a long take in Roblox Studio, measure the frame rate and say what it held. Redraw inside the outline too: a sheet that only slides or bends repeats its dents.
   A big glowing thing is never ONE picture that is moved, turned, grown or faded. Ask it of every main piece: does its picture or its
   outline change while it is on screen? A slash shows its ages side by side: white-hot at the blade, orange with crust behind it, the
   oldest end already falling apart while the blade still travels.
   - **Impacts:** a short bright core, then an offset SECOND push, then a wider pressure front with breaks; pieces thrown on arcs with
     drag, uneven, let go at staggered times.
   - **Smoke and puffs:** many overlapping lumps of mixed size with a hole through the middle; edges shear, wisps come off still touching
     their lump; each lump fades on its own time, outer ones first; a puff never turns back into flame or rotates as one solid outline;
     each puff drifts on its own path and slows. Age belongs to each puff: thick, then holes, then curled scraps, then nothing. A
     trail shows young and dying smoke side by side, goes on dissolving when time stands still, and nothing the viewer must read
     stands behind a young puff. A puff never only grows and fades.
     A small far puff starts torn: whole, it reads as a rock. Most of a puff's light belongs in its own painting: lit fully by a
     strong sun it gets hard wet highlights and black folds.
     Every puff, young ones too, has a soft ragged rim and only about 2 to 1 light to shade: a hard rim at 5 to 1 reads as rock
     near and as plastic or torn foil when thin.
   - **Releases:** their own one-shot sequence (holes, pieces separating, drifting, cooling) ending on an EMPTY frame.
   - **Liquids and waves:** pieces staggered along the real front, short groups of light on the chips, smoke or spray dragged along the
     floor, foam broken into pieces, a splash that comes back on its own path.
   - **The ground:** crescent shapes lying on the floor and dust lifted only by the event; never a flat disc spinning, never a straight
     floor line cut through a shape.
   - **Anything small that flies** trails something of its own, changes size on the way, and wobbles or curves: never a straight glide.
   - **A big heavy thing that is thrown** is the opposite: one road it never leaves, one speed curve that runs out, its size on
     screen its true size over its true distance, and it leaves from the very spot it holds in the drawn frame, on the first
     picture after it. Never three curves glued together at the hit.
   - **Auras, beams, bolts, slashes, ice, blasts, vortexes:** the rows in [references/kinds.md](references/kinds.md).
   Check: 8 frames in a row of each key moment show new shapes; the release's last frame is empty.
6. **After every fix:** rebuild and replay from the SAME camera, the earlier version kept. Change one cause per fault, name it, and film the
   fixes of one review in one run. Look for clipping, a whole shape fading on one clock, repeated accents, missing frames, hidden holes.
   Measure the cost on the real device before claiming it runs. A note names two things: what to change, and what stays. After the
   fix, show that nothing else changed (which files, which seconds of the film).
   Check: the new film and the earlier one from the same camera, side by side.

### C. Judge it
How to line up, measure and step through a take: [references/judging.md](references/judging.md).
1. Locked camera, steady frame rate. Line the concept up ONCE per view (one anchor, one scale). Compare the whole outline and one close
   crop at the key frame and its neighbours, the concept held still while the effect plays.
   Check: the concept and the film at the same second, lined up once per view.
2. Per frame: the spread of brightness, how much is vivid, exact repeated frames, the share of pixels changing. A frozen effect shows as a
   number. Check the first and last frame and every quiet stretch.
   Check: the per-frame numbers printed for the whole film, with no exact repeats in a moving stretch.
3. The loop: path, peak and contact match; empty spaces kept. Then the dark mass and highlights at the key pose: if detail washes out,
   cut the additive cover before touching colours; check on a bright AND a dark ground. One cause at a time. A setting for the
   whole picture (a tint, the darkness, the air) is judged at every key moment at once, never only at the one it was made for.
   Check: the key pose looked at on a bright and a dark ground; the one cause changed is named; a whole-picture setting was
   looked at on every key moment.
4. **All the way round.** Film the finished effect, in colour, from a camera that circles it while it plays slowly, and hold still moments
   from the front, side, back and above. A remake is also measured against its source at the same seconds.
   Check: the circle film was read: nothing thins out, turns to face the camera or shows a hard cut edge.
5. Decide at real speed; slow motion only to find causes. A last watch at normal speed (a great key frame can hide a slow layer).
   On that watch, follow each line of the continuity list from A4 through the whole move: one place, one pose, one object,
   every change with a cause on screen.
   Check: one watch at full speed after the last fix, with the continuity list ticked line by line.
6. **A check that cannot fail proves nothing:** break one layer on purpose once and see the measure get worse. If the break
   goes unnoticed, mend the check before this step is filed. A check that counts only solid pieces cannot see missing dust.
   Check: one deliberately broken layer, and the number that got worse.

### D. Hand over
The person is shown a film only when shapes, effects, dust and light all look finished. Grey films and test stills stay with
the builder; the board of A4 is the one exception.
Show the film with every fail named. The clean film (its raw take kept), the concept beside it at the same seconds, the
earlier version, the key timestamps, ONE concrete next fix, the open decisions, how to build it again, and what was not checked.
Before it goes out, a fresh reader who did not build it reads the frame sheets and the circle film; in one build six readers on every
frame sheet found what the builder missed.

### Roblox port (only for Roblox work)
Read [references/roblox.md](references/roblox.md) before the first mesh: the soft-edge setting, the surface that makes its own light,
bloom, limits, sorting, filming, and playing it in a game. Every Studio step (playing, pictures, recording) goes through `roblox-studio`.
- **Every mesh and picture of an effect in a game is an upload,** and an upload stays on the account for good. Emitters, beams and
  trails show no picture that was not uploaded: one made in code renders plain on them, with no error. Ask the account's owner before
  the first build. No yes: the effect stays as shapes built at play time, which need no upload, and the missing pictures are named.
- **An effect never stands in the path of the game's rules.** The rule's result (damage, a win, a door) is applied first; the effect is
  called after it and guarded, so an error inside it stops nothing.

### Measured traps (each one a check, not advice)
`references/checks.md`: the numbers, the tool that measures each, and what a fail looks like.

## Done means
- The clean film plays at full speed with everything in 3D, from every side, and each picture sharp.
- Each concept sits beside the film at the same second, and the match was looked at, not assumed.
- Every row of `references/checks.md` was measured on the film or the shapes and passed, or its fail is named.
- The earlier version is kept, and what was NOT checked is said in plain words.

## Gotchas
- The lights and clouds of a finished-looking round were flat sheets -> softness was wanted quickly, and this file was not reopened -> closed
  bodies, grey from five sides first.
- Edges came out hard and cut -> the part was not see-through at all -> 0.02 on the part. (`references/roblox.md`)
- White scratches through meteors and crosses -> one fibre picture on everything -> a picture per job.
- Specks and dark edge lines on small shapes -> several tones packed in one picture bled into each other -> one picture per colour.
- Most of the quality sheet was never filled in -> it was left for the end -> filled in every round.
- New solid sparks stood at full size for 0.2 s, giant stars on a menu -> a solid shape shows at its full size until its motion first sets it ->
  a particle made of a solid shape starts at size zero in its first frame. Trap to find such flashes: log everything that appears near the
  lens.
- A boss could not be beaten -> an error inside its effect stopped the code that ended the fight -> the rule's result first, the effect
  after it and guarded.

## Example
Request: "a water burst when the hero lands, cartoon style, about 1.5 s."
1. A: three concepts drawn as edits of the landing frame (the crouch, the burst peak, the settling spray); the motion brief: the eye
   follows a crown of water rising around the feet, a hole opens at its middle, droplets break off the rim and fall outward.
2. B: the crown built as a grey 3D ring of tapered lumps, looked at from five sides; colour as three shapes (deep outer water, a lighter
   inner wall set off-centre, broken white crest pieces); every mesh listed with its own picture (deep water, lit water, foam) and read back after the build; droplets on arcs with drag, each lump fading on its own time, the last frame empty.
3. C: filmed from the landing camera, held beside each concept; no repeated frames; the inner wall washed out on a bright
   ground, so the additive foam was cut before any colour change; the circle film showed the crown full from every side.
4. D: the clean film, the concepts beside it, the kept first version, and one next fix (the rim droplets read too even).

## Limits and hand-offs
- It makes an effect look good; the idea, the story, the style and the palette are the person's.
- No flash limit: this skill sets none.
- Putting an effect in a game is that game's job. Uploading meshes and pictures is the person's own step, on their own account, and only on
  their yes.
- Where the person's rules are stricter than this skill, those stand.

## Sources
- The method was studied from other makers' work and is written here in our own words. None of their pictures, meshes or files is
  included.
- The Roblox numbers marked **M** in [references/roblox.md](references/roblox.md) were measured in Roblox Studio by another effects
  maker. The numbers marked **O** are our own tests in Studio.
- No bought pack and no picture from one is part of this skill.
