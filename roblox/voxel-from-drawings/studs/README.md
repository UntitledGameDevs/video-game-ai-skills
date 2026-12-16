# The stud texture (step 11, studify)

Studify means one thing: lay a stud texture over the finished model. Nothing else changes.

Both pictures here were drawn by `make_stud.py` in this folder. Run `python make_stud.py` (needs Pillow) to draw them
again; it writes beside itself.

- `stud.png`: one brick face with one raised square stud, white and black shading on a see-through background. Laid
  over a Roblox Part as a `Texture` with StudsPerTileU and StudsPerTileV at 0.5, the part's own colour shows through.
- `stud_mesh.png`: the same flattened onto light grey (225, 225, 225), for meshes. On a mesh the picture MULTIPLIES
  the colour, so black shading on a clear background would turn the whole model black.
- Scale: one tile per 0.5 stud, the same everywhere on the model, so every stud is the same size.

Glowing parts (eyes, gems) stay plain glow: no studs on them.
