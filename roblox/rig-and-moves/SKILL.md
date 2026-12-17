---
name: rig-and-moves
description: Rigs a built Roblox model and checks it moving. Roblox R15 and R6 for avatars, on Roblox's own joint points, played with your own animations; or the model's own bones for creatures, with an idle, a move cycle and a signature move keyed in Blender. Every move is filmed as if in the game. Use when a making skill reaches its rig step, or the user says "rig it", "make it move", "test the animations", "it breaks when it runs". Not for making gameplay or fitting moves to a character; those are other jobs.
---

# Rig and moves

A model is not done until it moves. A rig shows what the drawing could not: a piece that floats, a cloth that
tears, a jaw that cannot open. Two kinds of rig, one way of checking: play it, film it as the game would, look.

## Takes (from the calling skill)
- The built model (each part its own object, with its owner part named) and its sizes.
- The rig kind: **R15 and R6** (a Roblox avatar: both, always, from the same parts and one size table) or **own
  bones** (a creature: any body shape).
- The moves wanted: for R15 and R6, the animations to play; for own bones, the idle, a move cycle, one signature
  move, and any more the user asks for.
- The moving parts and sockets the concept names (a jaw, tail segments, wings, orbs, an effect socket).

## Gives back
- The rigged file or files: one per rig kind.
- A film per move in the run's `show/`, and a line per move: what passed, what read wrong on screen.
- For avatars: `moves.json`, the arm contacts measured for whoever makes the animations.

## Rules that always hold
- **Test every version with your real animations** [prose]: every kept build is played with real moves before the
  user judges it done. Still pictures pass builds that break in motion.
- **R15 and R6, always both** [prose], from the same parts and the same size table.
- **Real Roblox proportions** [enforced by `rig_points.py`]: Roblox's default body scaled by the body scales, never
  invented sizes. The joint points are Roblox's own.
- **Each part rides one bone whole** [prose]: rigid, no bending inside a part. A part that moves on its own (head,
  jaw, limbs, tail segments, wings, floating orbs, hands) is its own part with its own pivot, parented to the part
  it rides.
- **Limb blocks stay whole** [prose]: never cut a body block or add a piece at a joint to hide a gap; fix joints
  through motion. Cloth that crosses a joint is split at the joint, one piece per part it lies on.
- **The shape follows the drawing, never the moves** [prose]: an arm passing through the head, hair, hat or body
  is the animation side's job. Never shrink, move or trim a piece to clear an arm.
- **Effects are separate from the model** [prose]: fire, breath and magic are never baked into the mesh. At rest
  the mouth is closed and plain; the jaw is its own part on a jaw bone so the rig opens it; the effect comes out of
  a named socket (an empty such as `MouthFire`) where the game attaches its own effect. Film-only effects are
  separate objects, kept out of the export.
- **Filmed as if in the game** [prose]: a plain grey baseplate, a game-height camera that follows, each move
  played two or three times. The user sees videos, never stills.

## Steps
Copy this checklist and tick it as you go. `<skill>` is this skill's folder. The builder runs these steps.

1. **Rig.**
   - R15 and R6: `python <skill>/scripts/rig_points.py R15 --scale <height,width,depth,head> --out sizes-rig.json`
     (then `R6`) gives every part's size and every joint's point from Roblox's default rigs
     (`references/standard-rigs.json`). Each part goes to its Roblox joint point, each attached piece to the part
     it names. One bone per Roblox part, Roblox's names; a piece gets its own bone only for motion it needs (a
     cloud's sway). Build R15, then R6, from the same parts, by script.
   - Own bones: bones at the joints; every moving part and socket the concept names; each part parented whole.
   Check: `rig_points.py R15` stands 5.458 studs at scale 1 and `R6` 5.000; both rigs build; each joint turned
   alone moves only its own part and the pieces it owns (look at a render).

2. **The moves.**
   - R15 and R6: your own animations, played on both rigs as they are: at least a run, a jump, a wave, a punch and
     a dance, plus any the brief needs. Play at the true time between keys, never the nearest frame of a 24, 48 or
     50 fps clip.
   - Own bones: keyed in Blender for this creature: an idle (breathing, sway, tufts and tail following) that loops
     without a jump, a walk or move cycle, and one attack or signature move. A creature with an effect move gets a
     jaw (or hand) bone and a named socket for the effect.
   Check: every move plays on every rig it is for.

3. **Film and look.** Every move filmed as the rules say. You look at frames from several angles, then the user
   sees the films.
   Check: every piece stays on its owner part and moves with it; cloth that crosses a joint bends with the right
   part; nothing stretches, tears, floats or passes through another part in a way that reads on screen; no skipped
   frames; the idle's first and last poses are equal.

4. **Fix in the right place.** A model miss is fixed in the rig, the pivot or the cloth split, never by changing a
   shape away from its sheet. An R15 elbow can open a gap at deep bends: fix it through motion (the forearm sliding
   into the upper arm), never by cutting a block. Arm contacts (worst gap, share of the arm inside the body,
   frames) are written in `moves.json` for whoever makes the animations, and never fail a build here.
   Check: each move's result on each rig is written, with what was fixed where.

## Done means
- Every rig builds and each joint moves only its own parts; every move was played and filmed; the idle loops.
- Each move's result is written per rig; the user has seen every move.

Report lines for the calling skill's report:
```
Rig: <R15 + R6 | own bones, <n> bones>; sockets: <names, or none>
Moves: <n> (<names>) x <rigs>; model checks pass <k>; idle loops <yes/no>; reads wrong: <move: what>
```

## Gotchas
- **Still checks pass builds that break in motion.** Builds that passed every still check came apart when
  animation clips were played on them. Animations are a step of their own, every version.
- **One cloth piece across a joint gets cut.** A sash that was one piece on the lower torso was cut by the legs
  when running. Split, its band stays on the torso and each tail goes with its own leg.
- **A joint piece glitches.** A mitred piece added at the elbow flickered in and out as the arm bent. Fix joints
  through motion only.
- **A clip played frame for frame runs fast.** A 24 fps clip played one clip frame per video frame runs a quarter
  too fast at 30. Play clips by time.
- **Effects baked into the mesh cannot be turned off.** A mouth modelled full of fire cannot close or animate.
  Model a plain closed mouth, give the jaw its own bone, and let the effect come out of a socket.
- **A check says a move is not broken, not that it looks right.** The user judges from the film.

## Example
An illustration of the order, for a dragon boss on its own bones. Bones go at the joints: spine, neck, head, jaw,
four legs, tail segments, wings. An empty named `MouthFire` sits at the mouth. The idle is keyed to loop, then a
walk and a fireball move in which the jaw bone opens. Each is filmed on the grey baseplate, played twice.
```
Rig: own bones, 30 bones; sockets: MouthFire
Moves: 4 (idle, walk, jaw open, fireball) x 1 rig; model checks pass 4; idle loops yes; reads wrong: none
```

## Limits and hand-offs
- No animations ship here: play your own on both rigs. There is no shared move library for creatures; each
  creature's moves are keyed for it.
- No rig builder ships here: the builder writes the rig script for the model from `rig_points.py`'s numbers.
- `rig_points.py` scales by height, width, depth and head only. Body type and proportion change the part meshes
  and are not modelled: read those sizes from Studio.
- An effect socket's direction changes axis on export (Blender is Z up, glTF is Y up). Check it when you first
  attach an effect in Roblox.
- Gameplay (following, attacking, AI) is not this skill's job.
