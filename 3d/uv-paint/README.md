# uv-paint

A Claude Code skill that paints any 3D model through its UV map, in twelve checked steps.

Think of a sewing pattern. A model's skin is cut open and laid flat on one sheet. The painter, an image model, only ever sees that flat sheet. So this skill checks the pattern before any paint, tells the painter what each piece is and where its edges are, then lays the real model back over the painting and photographs the model wearing it.

The AI that follows the skill reads `SKILL.md`. This page is for people.

## What it does
1. Asks two questions first: base colour only or bumps and finish too, and how worn the edges are.
2. Draws a colour-by-number template of the model's real UV layout, with an edge guide beside it. A bad pattern stops here, before a picture is spent.
3. Puts a sheet of rings on the model. A ring that wraps as an oval shows stretched UVs.
4. Makes one picture call per sheet and files the result untouched.
5. Grades the colours, lays the saved mesh's wire over the painting, and photographs the painted model from one saved camera and light.
6. Fixes only the miss, with a focused edit. The first painting is always kept.
7. Lays the guide, the painting and the photographs side by side, one row per revision.
8. On request, makes normal, roughness and metal maps from a relief, and measures what they do on the model under a moving lamp.
9. Reopens the exported file and checks the pictures are really attached.

## What you need
- A model that is built and unwrapped: its `.blend` and a saved `.glb`.
- A concept picture to match, and a texture key (a small file that says which colour is which material).
- Blender 4.5 or newer.
- Python 3 with numpy, Pillow and SciPy.
- An image model that edits from attached pictures. We use ChatGPT image generation.

## What is in the folder
- `SKILL.md`: the steps the AI follows.
- `references/paint.md`: what the build must do first, the texture key, what each stop means, the numbers.
- `scripts/uv_guide.py`: draws the template and the edge guide (runs inside Blender).
- `scripts/uv_health.py`: checks the pattern, the paint cover and the attached pictures on the saved file.
- `scripts/paint_look.py`: photographs the model wearing a picture (runs inside Blender).
- `scripts/paint_record.py`: the record of the answers and every picture call.
- `scripts/texture_check.py`: grades the painted colours against the key.
- `scripts/paint_sheet.py`: the side-by-side history picture.
- `scripts/relief_maps.py`: height, normal, roughness and metal maps from a relief.
- `scripts/texkey.py`, `colorlab.py`, `names.py`, `edge-words.txt`, `relief-words.txt`: shared helpers and the painter's words.

## What it will not do
- Build or unwrap the model. The making skill does that first.
- Put the painting on the model for export. That is one line in your build script.

Back to the [3D section](../README.md).
