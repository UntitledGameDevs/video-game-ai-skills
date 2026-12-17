# studify

A Claude Code skill that lays a stud texture over a finished 3D model.

Studify means one thing: the classic brick studs, laid over the finished model. No new parts, no reshaping, no recolouring.

The AI that follows the skill reads `SKILL.md`. This page is for people.

## What it does
1. Lays square studs over every visible face, one tile per half stud, so a big part and a small part show the same stud size.
2. Lets each part's own colour show through.
3. Leaves glowing parts plain.
4. Writes a studded copy beside the plain export, ready for a Roblox MeshPart.

## What you need
- A finished model in Blender 5.
- Python 3 with Pillow, only if you want to redraw the stud picture.

## What is in the folder
- `SKILL.md`: the steps the AI follows.
- `studs/stud_mesh.png`: the studs on light grey, for meshes.
- `studs/stud.png`: the see-through studs, for a Texture on a Roblox Part.
- `studs/make_stud.py`: the script that draws both.

## What it will not do
- Build, reshape or recolour anything.
- Build a world out of studded Parts. That is another job.

Back to the [Roblox section](../README.md).
