---
name: model-check
description: Checks a built 3D model against its concept views. Renders it on the same locked cameras, lays its outline over each view, films it turning beside the concept, and runs the round rule (one change a round, keep the best, stop) or one fix round. Use when a making skill reaches its check step, or the user says "check it against the concept", "compare the model", "film it turning", "is it better than the last one". Not for drawing the views; that is concept-views.
calls: concept-views
---

# Model check

Numbers find what moved; eyes judge what it looks like. This skill lays the build over its views from the same
cameras, films it turning beside the concept, and decides when to stop.

## Takes (from the calling skill)
- The build (a .blend, or each part's file) and the model's views from `concept-views` (`views/`, part sheets when
  there are parts, `sheet-read.md`).
- Which mode to run: **rounds** (a part judged against its own sheet round by round, up to the caller's cap) or
  **one fix round** (the whole model checked once, fixed once, rendered again, stopped).
- The caller's own list of what to check (its look rules, its common traps).

## Gives back
- Renders on the locked cameras, an outline overlay per view, and a labelled turning film beside the concept, in
  the run's `show/`.
- `rounds.md` per part (each round: three differences seen, the one change, better or not, the best so far), or
  the fix round's list (found, fixed, still off).
- Known limits: what is still off, written, never chased.

## Rules that always hold
- **Same cameras as the views** [enforced by concept-views' `sheet_cameras.py`]: every render uses the views'
  framing, so the overlay compares like with like.
- **One scorer** [enforced by `outline_match.py`]: the match to a sheet or the concept is measured one fixed way
  for every version and every builder, never a builder's own method. Builders that each score themselves give
  numbers nobody can compare.
- **Four sides only, and only where the concept agrees** [prose]: the same rule as `concept-views`; the
  three-quarter is for the eye.
- **Keep the best, one change a round, stop** [prose; each part's `rounds.md`]: each round makes one change and is
  compared with the best so far, view by view. A round that is not clearly better by eye goes back to the best, and
  that piece stops there. If a bar still fails, the best version is kept and marked open with its numbers.
- **One fix round, then stop** [prose; the caller picks this mode]: compare the four renders with the concept view
  by view, fix everything found in ONE round, render again, and stop. Never loop. The user's notes start the next
  round.
- **Numbers first, then eyes** [prose]: a number finds what moved; it cannot see structure. A tool's own "passed"
  is not evidence that it looks right.
- **Compare with the best earlier version, not only the last** [prose]: a later version can improve the front and
  quietly lose the profile.
- **The user sees videos, never stills** [prose]: the turning film is the verdict's evidence.

## Steps
Copy this checklist and tick it as you go. `<skill>` is this skill's folder. The builder runs these steps; you are
the second eye, never the hands.

1. **Render on the locked cameras.** Front, back, left, right and the three-quarter, at the model's height, with a
   key, a fill and a back light (the back view goes dark without one), on a plain floor.
   Check: five renders at the views' framing.

2. **Overlay and compare.**
   `python <skill>/scripts/outline_match.py <out>.png front=<view> <render> side=... back=... right=...`
   on the four sides, written beside the last and the best earlier versions. Compare view by view: silhouette and
   proportions (head size and height, limb length and reach, against `sheet-read.md`'s numbers), every listed part
   present and in its place, colours right, each named feature, plus the caller's own list. For an attached piece's
   place: `python <skill>/scripts/place_check.py <piece>.png --whole <whole>.png --names front,side,back,right`.
   Check: one overlay per scored view in `show/`; the differences written; a view that fell is fixed or its loss
   explained.

3. **The round.** In rounds mode: name three differences you SEE, make ONE change, render again, compare with the
   best so far; keep it only if clearly better by eye, otherwise go back to the best; stop when a round is not
   clearly better or at the caller's cap. In one-fix-round mode: fix everything found in one round, render again,
   save, stop.
   Check: `rounds.md` (or the fix list) says what changed and which version is kept; nothing is chased past the cap.

4. **The turning film.** A slow turn of the kept version with one fixed camera, labelled, beside the concept:
   `blender --background <model.blend> --python-exit-code 1 --python <skill>/scripts/turn_film.py -- <out.mp4> [--clay] [--label "text"]`
   (`--clay` for a clay turn; the script's first lines list every option). You look at frames from several angles
   before the user sees it. Once a film is checked, delete its frames and keep the film.
   Check: the film is in `show/` and was sent as a video.

5. **The verdict.** The user judges from the film; their words go into `BRIEF.md` word for word.
   Check: the verdict is in `BRIEF.md`; what is still off is written as known limits.

## Done means
- Every scored view has its overlay; the round rule was followed and the best version kept.
- The turning film beside the concept was sent; the user's verdict is written.

Report lines for the calling skill's report:
```
Check: <rounds | one fix round>; kept round <n> of <part>; outline on four sides <lowest %> (best earlier: <%>); fixed: <what>
Known limits: <what is still off>
User's verdict: <words>
```

## Gotchas
- **Keep the best and stop.** Round after round of fixes rarely beats one careful round; extra rounds tend to
  break what was right.
- **The outline cannot see inside the outline.** A piece passed its outline number and still looked wrong inside.
  Numbers first, then eyes; the eye decides.
- **A later version can lose what an earlier one had.** One improved the front and quietly lost the profile.
  Compare with the best earlier view, not only the last.
- **Common traps on chunky builds:** spikes on rings render as needles when their flat side faces the camera
  edge-on; a trim that sits only behind the neck vanishes from the front (bring its ends forward); a cape that is
  only a back panel disappears from the front (wrap it around the sides); short legs or a sunken head make it squat
  (check the crotch and chin heights against the numbers).
- **A piece can pass every check and sit in the wrong place.** A hat copied its owner part's size, came out too
  small and hung off the back. Each attached piece's own size and place, checked by `place_check.py`.

## Example
A voxel creature, one fix round (the "one polish pass"). Four renders are laid over the four views. Found: the
collar trim is hidden from the front, and the legs are short against the sheet's crotch height. Both are fixed in
the one round, the model is rendered again and saved, and the round stops. The turning film goes to the user.
```
Check: one fix round; outline on four sides 81% (best earlier: 74%); fixed: collar trim brought forward, legs lengthened
Known limits: the tail's last segment is thicker than drawn
User's verdict: "good, ship it"
```

## Limits and hand-offs
- The views and their agreement: `concept-views`. The build itself and what counts as right for this kind of
  model: the calling skill.
- The bars point; the user's eye decides.
