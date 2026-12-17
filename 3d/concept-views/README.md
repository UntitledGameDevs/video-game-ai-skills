# concept-views

A Claude Code skill that draws a model's concept as separate views and checks they agree.

A concept is a promise; the views are the blueprint the build is held to. Every view is its own picture, on the same locked cameras the build is later filmed on, so a drawing and a render can be laid one over the other.

The AI that follows the skill reads `SKILL.md`. This page is for people.

## What it does
1. Draws the whole model in four views and a three-quarter, one view per picture, each guided by the first.
2. Checks the views show the same model.
3. Draws a sheet for every part when the making skill asks for part sheets, and holds each one to the concept.
4. Reads the sheet like a blueprint: a scale, the height of every landmark, the parts list, a colour for every material.
5. Shows you the views before anything is built.

## What you need
- A making skill that calls it, and [builder-run](../builder-run/README.md).
- Python 3 with numpy, Pillow and SciPy. Blender 5 for `sheet_cameras.py`.
- An image tool the builder can call. None ships here.

## What is in the folder
- `SKILL.md`: the steps the AI follows.
- `scripts/sheet_cameras.py`: the locked cameras (runs inside Blender).
- `scripts/sheet_agreement.py`: do a sheet's views agree, and do their heights match at one scale.
- `scripts/views_agree.py`: the quick outline check, front against back and left against right.
- `scripts/concept_match.py`: does a part's drawing stay true to the concept.
- `scripts/sheet_join.py`: pieces separate views into one labelled sheet.
- `references/`: how the concept match is measured, and how to read a drawing for sculpture.

## What it will not do
- Build anything. The making skill does that.
- Decide the look or the pose. Those come from the making skill.

Back to the [3D section](../README.md).
