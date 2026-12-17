---
name: detail-polish
description: The one detail polisher for 3D characters. Hair, muscles on carved blocks, and small details (a hat, a cape, buckles, trim, a face print), each built by the builder after the big forms are done and checked up close against the concept. Use when a character skill reaches its detail step, or the user says "polish it", "do the hair", "the muscles look flat", "add the details", "redo the hat". Not for the big forms or the whole-model check; those are the calling skill and model-check.
calls: builder-run, model-check
---

# Detail polish

The big forms are built; now the close-up work. Think of a figure painter's last pass: the hair sculpted lock by
lock, the muscles pressed into the clay, the buckles and trim added. This skill holds all of it in one place, with
one set of rules and a part for each kind of detail:

1. **Hair**: drawn from the concept, then one big mass, then broad overlapping locks, checked against the concept.
2. **Muscles**: a short list of shallow masses per face of a carved block, tuned round by round.
3. **Small details**: any piece the character is known by (a hat, a cape, a halo, a weapon) and the small things
   (buckles, buttons, trim, seams, a face print).

The method for all three is in [details](references/details.md). Read its rules and the part you are about to run,
whole, before you start that part.

## Takes (from the calling skill)
- The built model at a clean big-form stage, with its part sheets and views (from `concept-views`).
- Its part map and sizes: every part and attached piece, its owner part, its own size and place, and where blocks
  touch (the contact patches).
- The calling skill's style page: which detail is shape and which is paint for this kind of model.
- Which of the three parts the character has.

## Gives back
- Each polished piece, put back on the whole model on every rig, filmed turning beside its sheet and on the body.
- One report line per part, with numbers from your own re-runs of the checks.

A part the character does not have is skipped and written so.

## Rules that always hold
- **The builder does it all** [checked from the run's log]. It draws, writes the lists, builds, looks and changes
  its own work. You only relay the user's notes, keep the record, and re-run the checks on the handed-back files.
  When the user asks for a detail ("the arms look flat", "redo the hair"), start the builder on it by `builder-run`
  with a prompt for just that part, and never build it yourself.
- **You re-run the checks** [prose; each report line says whose run it is]. Running a check is not building: the
  report's numbers come from your runs of `hair_check.py`, `clay_compare.py` and model-check's tools, never from
  the builder's say-so.
- **The concept is the target** [prose]. Each piece is checked against the concept's own view of it, never only
  against the builder's own drawing. A drawing can agree with its other views and still be the wrong hair.
- **Four sides only** [enforced by `hair_check.py`; prose elsewhere]: front, back, left and right, and only where
  the concept's views agree with each other. The three-quarter is for the eye.
- **Keep the best, one change a round, stop** [prose; by `model-check`'s round rule]: 5 rounds at most, 8 for
  muscles. Then the best version is kept, marked open with its numbers if a bar still fails, and the run goes on.
- **Shape or paint, decided once** [prose; the calling skill's style page]. Never read a shape from a drawing's
  shading: the shading is the light, not the shape.
- **Flat where blocks meet** [prose]: no detail on a joint end or on the patch a neighbour touches.
- **The shape follows the drawing, never the moves** [prose]: never thin, move or trim hair, a hat or a cloud to
  make room for an arm. Arm clearance is the animation side's job.
- **Shown on film, up close** [prose]: each piece is filmed turning beside its sheet at the same camera and size,
  filling the frame, then on the whole body.

## Steps
Copy this checklist and tick it as you go. `<skill>` is this skill's folder; `<skills>` is the folder that holds it
and the other skills.

1. **Which parts.** From the calling skill's part map, list which of the three parts this character has, and the
   pieces in each.
   Check: every piece the concept shows is in one part, or written as skipped with why.

2. **Hair**, if the character has hair, by [details](references/details.md), Part 1: the hair card, the cut-outs,
   the hair sheet on the blank head, the build-order sheet, the build stage by stage, the model check, the paint
   and the film.
   Check: `LIKENESS PASS` and `MODEL PASS` from `<skill>/scripts/hair_check.py`, or each view under the bar written
   with its reason; every named form ticked on the film.

3. **Muscles**, if the concept shows them, by [details](references/details.md), Part 2, one carved block at a time,
   a left part first and its right mirrored: the list ([clay muscles](references/clay-muscles.md)), the build with
   `<skill>/scripts/clay_muscles.py`, the compare with `<skill>/scripts/clay_compare.py`, the rounds.
   Check: before paint, `python <skill>/scripts/form_match.py <sheet view> <clay render>` PASSES on every scored
   view of every carved block (forms at least 0.50, depth 0.50 to 2.00), or a view it fails while the clay reads as
   the drawing by eye is written with why; on the body film at play size every face's forms can be seen.

4. **Small details** by [details](references/details.md), Part 3: the named forms written first, each piece built
   alone from its sheet, painted, and filmed.
   Check: each piece's outline at least 75% on four sides
   (`python <skills>/model-check/scripts/outline_match.py ... --bar 0.75`, measured with the base its sheet draws
   it on and alone); its place passes `<skills>/model-check/scripts/place_check.py`; every named form is seen on
   the film.

5. **Back on the body.** Every polished piece is put back on the whole model on every rig, filmed turning, and the
   film goes into the run's `show/`.
   Check: nothing the concept rests on the body stands off it (at most 0.05 studs); the user has seen the film.

## Done means
- Every part the character has was run, or written as skipped; every check above passed or is open with its
  numbers and its reason.
- Each polished piece was filmed alone beside its sheet and on the body; the user has seen the films.

Report lines for the calling skill's report (each from your own run of the check):
```
Hair: like <PASS|FAIL> (per view), model <PASS|FAIL> (per view), rounds <n>, open: <what or nothing>
Muscles <Part>: best round <n> of <n>; masses per face <front>/<side>/<back>/<inner>; long forms <n>; open: <what>
Small details: <piece: verdict>; open: <piece: why>
```

## Gotchas
- **Hair goes wrong in two places.** First the drawing drifts: a builder redraws the hair in its own idea and then
  builds that faithfully. Then the build goes thin: round tubes with nothing under them read as strings. One big
  mass first, then broad overlapping locks, checked against the concept's own cut-out.
- **The outline cannot see inside the outline.** An arm's drawing had full muscles filling each face; the built arm
  was a flat box with the muscles only painted, and it passed its outline. Every carved block's clay render is
  compared with its drawing (`form_match.py`).
- **Shallower is not softer.** A lower arm built shallower to look "less defined" read as a plain box on the body
  film. Softer edges at the same depth.
- **A row of round masses is not a long form.** A forearm ridge built from overlapping round masses broke into
  lumps. Build a long form as ONE tapered shape.
- **Trading shape for arm room loses both.** Rounds spent thinning hair to clear a punch left the hair thin, and
  the punch still hit it. The shape follows the drawing.

## Example
An illustration of the order, for a character with hair and muscles and one hat.
1. Which parts: hair (1 piece), muscles (upper arms, lower arms, torso), small details (a hat, a belt buckle).
2. Hair: the card is written from the concept; the sheet is drawn on the blank head; the build goes mass first,
   then five stages of locks; `hair_check.py like` and `model` are run by the builder and again by you.
3. Muscles: the left upper arm first. Its list has four masses on the front face. Three rounds; the second is kept.
4. The hat: its named forms written, built alone, checked for outline and place, filmed beside its sheet.
5. Everything goes back on both rigs and is filmed turning.

## Limits and hand-offs
- The run itself (the folder, the prompts, the log check): `builder-run`. The round rule and the whole-model check:
  `model-check`.
- The hair checks assume hair on a head. Fur, manes and beards may use the same steps.
- Hair close to skin colour may blur the masks; give `--skin` from the hair card.
- The shared muscle tool makes round masses only. A long form is built in the builder's own copy of the tool, and
  the report says so.
- Treat a number as a pointer and let the user's eye decide.
