---
name: studify
description: Lays a stud texture over a finished 3D model. Square studs, all the same size, on every visible face, with each face's own colour showing through, and a studded copy written beside the plain export for Roblox. Use when a making skill reaches its stud step, or the user says "studify it", "add studs", "make it look like bricks". Not for building, reshaping or recolouring anything; it is the texture only.
---

# Studify

Studify means one thing: lay a stud texture over the finished model. No new parts, no reshaping, no recolouring.
The texture only.

## Takes (from the calling skill)
- The finished model, saved, and its plain export (the one the calling skill's checks pass on).
- Which parts glow. They stay plain glow.

## Gives back
- The model studded, for every film from here on.
- `<name>-studs.glb` beside the plain export: its UVs laid by world size, `studs/stud_mesh.png` as its colour
  picture, for a Roblox MeshPart whose Color is white. The plain export stays exactly as it was.

## Rules that always hold
- **Studs last, all the same size, on every part** [prose; step 2's close frame]: one tile per 0.5 stud
  everywhere, projected by world size from all six sides, so a big part and a small part show the same stud size
  and no stud stretches.
- **The part's own colour shows through** [prose]: `stud_mesh.png` multiplies the face's flat colour (it is light
  grey under white and black shading), so colours are unchanged under the studs.
- **The plain export is kept** [prose]: the calling skill's checks run on it. The studded file is written beside
  it.
- **Glow stays plain** [prose]: glowing parts (eyes, gems) get no studs.

## Steps
Copy this checklist and tick it as you go. `<skill>` is this skill's folder. The builder runs these steps.

1. **Lay the studs.** Project UVs on every visible face by world size at one tile per 0.5 stud (Blender's Box
   projection, or the same idea in a script). Give each colour a material that multiplies
   `<skill>/studs/stud_mesh.png` ([the stud texture](studs/README.md)) with the face's flat colour. Leave glow
   parts plain.
   Check: every part that does not glow carries the stud material.

2. **Look close.** A close frame on a big flat part, a small part, and a curved or slanted part.
   Check: square studs, all the same size, no stretching across curved or slanted parts, the part colours
   unchanged under them; glow parts plain.

3. **Write the studded file.** `<name>-studs.glb` beside the plain export, then reopen it in a clean Blender
   scene.
   Check: it reopens; the plain export is unchanged (same size and date as before this skill ran).

## Done means
- A close frame shows even square studs on every part, with the colours unchanged.
- The studded file reopens; the plain export is untouched.

Report line for the calling skill's report:
```
Studs: 0.5 stud tile on <n> parts (<k> glow left plain); <name>-studs.glb reopened <yes/no>
```

## Gotchas
- **A see-through stud picture turns a mesh black.** On a mesh the picture multiplies the colour, so black
  shading on a clear background blacks out the model. Use `stud_mesh.png` (the studs on light grey) for meshes, and
  `stud.png` (see-through) only as a `Texture` on a Roblox Part.
- **A tile with a border shows a grid.** A stud tile with an outline round the brick face draws lines across every
  part. The picture here has no seam, so the tiles join cleanly.
- **A flat-colours check fails on the studded file, on purpose.** It has a picture texture. Run style checks on
  the plain export.

## Example
An illustration of the order, for a creature of 126 parts, one of them a glowing eye. The 125 parts that do not
glow get the stud material at one tile per 0.5 stud. Close frames of the shell (big and flat), a toe (small) and
the neck (curved) show the same stud size on all three. The studded copy is written and reopened.
```
Studs: 0.5 stud tile on 125 parts (1 glow left plain); phone-snail-studs.glb reopened yes
```

## Limits and hand-offs
- Studify is the texture only. Building a world out of studded Parts is another job.
- Redrawing the stud picture: `python <skill>/studs/make_stud.py` (needs Pillow; it writes beside itself).
