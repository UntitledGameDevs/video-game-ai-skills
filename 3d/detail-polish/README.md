# detail-polish

A Claude Code skill that polishes a 3D character's details: hair, muscles and small pieces.

Think of a figure painter's last pass. The big forms are built; now the hair is sculpted lock by lock, the muscles are pressed into the clay, and the buckles and trim go on. All of it lives in this one skill, with one set of rules.

The AI that follows the skill reads `SKILL.md`. This page is for people.

## What it does
1. **Hair:** writes a hair card from the concept, draws the hair on a blank head, builds one big mass and then broad overlapping locks, and checks the result against the concept.
2. **Muscles:** a short list of shallow masses per face of a carved block, tuned round by round and compared with the drawing in clay.
3. **Small details:** a hat, a cape, a halo, a weapon, buckles and trim, each built alone from its own sheet and checked for size and place.
4. Puts every polished piece back on the body and films it up close and on the whole model.

A part the character does not have is skipped.

## What you need
- A making skill that calls it, with [builder-run](../builder-run/README.md) and [model-check](../model-check/README.md).
- Blender 5, FFmpeg, and Python 3 with numpy, Pillow and SciPy.

## What is in the folder
- `SKILL.md`: the steps the AI follows.
- `references/details.md`: the method for hair, muscles and small details.
- `references/clay-muscles.md`: the muscle list's format.
- `scripts/hair_check.py` and `hair_masks.py`: the hair checks (the masks run inside Blender).
- `scripts/clay_muscles.py`, `clay_compare.py` and `form_match.py`: the muscle build and its checks.

## What it will not do
- Build the big forms. The making skill does that first.
- Change a shape to make room for a move. The shape follows the drawing.

Back to the [3D section](../README.md).
