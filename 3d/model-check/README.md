# model-check

A Claude Code skill that checks a built 3D model against its concept views.

Numbers find what moved; eyes judge what it looks like. The skill renders the build on the same cameras as its views, lays one over the other, films the model turning beside the concept, and decides when to stop.

The AI that follows the skill reads `SKILL.md`. This page is for people.

## What it does
1. Renders the build from the views' own cameras.
2. Lays each render over its view and scores the outline one fixed way, so every version can be compared.
3. Runs the round rule: one change a round, keep the best, stop. Or one fix round for the whole model, then stop.
4. Films the kept version turning beside the concept.
5. Writes down your verdict and what is still off.

## What you need
- A making skill that calls it, with [concept-views](../concept-views/README.md) and [builder-run](../builder-run/README.md).
- Blender 5, FFmpeg, and Python 3 with numpy, Pillow and SciPy.

## What is in the folder
- `SKILL.md`: the steps the AI follows.
- `scripts/outline_match.py`: the one scorer, view by view.
- `scripts/place_check.py`: is each attached piece the concept's size, in the concept's place.
- `scripts/turn_film.py`: films a model as one slow turn (runs inside Blender).

## What it will not do
- Draw the views. That is concept-views.
- Chase a number past the round cap. The best version is kept and the rest is written down.

Back to the [3D section](../README.md).
