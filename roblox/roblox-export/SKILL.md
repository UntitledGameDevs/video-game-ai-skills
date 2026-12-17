---
name: roblox-export
description: Exports a finished 3D model from Blender for Roblox. One mesh per part or per bone group, every mesh under Roblox's triangle limit, one file per rig with its bones and moves, reopened clean and checked. Use when a making skill reaches its export step, or the user says "export it", "get it ready for Roblox", "check the triangles", "is it too heavy for Roblox". Not for importing into Roblox Studio or uploading; that is the user's own step.
---

# Roblox export

The last door out of Blender. A model that looks right in Blender is not yet a Roblox model: Roblox refuses a mesh
over its triangle limit, and a file that does not reopen clean is not the file that was checked.

## Takes (from the calling skill)
- The finished, rigged model and its moves, saved.
- The rig kind: R15 and R6 (one file per rig, the same parts and one size table), or the model's own bones.
- How to split it: one mesh per part, or per bone group; and colours as flat materials, or painted pictures.

## Gives back
- One .glb per rig, beside the saved .blend, and `parts.json` (each mesh's owner, triangles, materials and picture
  sizes).
- `export_check.py`'s result, and the reopen check.

## Rules that always hold
- **Every mesh under Roblox's limit** [enforced by `export_check.py`]: 20,000 triangles a mesh when this was
  written. Look the limit up in Roblox's current documentation, never from memory, and change the number in the
  script if it moved. A mesh over it is split, never thinned out of its look without the user's word.
- **Each moving piece its own mesh** [prose]: a part that rides its own bone is never merged with its neighbour.
- **One file per rig, reopened clean** [prose; step 3]: the file checked is the file that ships.
- **What passed where is kept apart** [prose]: in Blender, in Studio, and still open are written separately.
- **Into Roblox only on the user's yes** [prose]: nothing goes onto their account without it.

## Steps
Copy this checklist and tick it as you go. `<skill>` is this skill's folder. The builder runs steps 1 to 3.

1. **Split and name.** One mesh per part or per bone group (and per colour when colours are materials), each named
   for what it is; attached pieces their own meshes; film-only effects left out.
   Check: no mesh named `Cube`, `Mesh` or the like; every moving piece is its own mesh.

2. **Export.** One .glb per rig with Blender's glTF exporter, with its bones and moves; `parts.json` beside it.
   Check: `python <skill>/scripts/export_check.py <file.glb>` ends PASS for every file.

3. **Reopen clean.** Open each .glb in a clean Blender scene, count its meshes, bones and moves against what was
   exported, and turn the joints.
   Check: the same counts; no missing picture or material; the joints turn.

4. **Into Roblox Studio (the user's step, only on their yes).** Import beside a default avatar in a test place:
   scale, colours, and for an avatar spawn, idle, walk and jump, filmed.
   Check: tested in Studio, or written "not imported" with the reason.

## Done means
- Every file passes `export_check.py` and reopens with the same counts.
- The report keeps apart what passed in Blender, what was tested in Studio, and what is still open.

Report line for the calling skill's report:
```
Export: <rig>: <n> meshes, <t> triangles (largest <t>); reopened <yes/no>; Studio <tested / not tested>
```

## Gotchas
- **One big mesh slips past.** A character's hair was a single mesh of over 26,000 triangles and nobody had counted
  it. Every mesh is checked; a big one is split.
- **Colours as pictures weigh more than colours as materials.** A build with a picture texture per colour came out
  many times heavier than the same model with flat materials. Flat colours stay materials.
- **The file you checked must be the file you ship.** Export, then reopen that same file: a model that is right in
  the .blend can lose a material or a bone on the way out.

## Example
The storm dragon boss from `voxel-from-drawings`: one .glb with its 30 bones and four moves, one mesh per part,
flat colours as materials.
```
python <skill>/scripts/export_check.py storm-dragon.glb
```
It lists each mesh's triangles, then the total, then PASS.
```
Export: own bones: 156 meshes, 17,384 triangles; reopened yes; Studio not tested
```

## Limits and hand-offs
- No optimizer ships here. The export is the model as built, split to the limit. Making lighter detail levels is
  left to you.
- Importing, testing and uploading in Roblox Studio are the user's own steps.
- `export_check.py` counts triangles only. A technical checker for Roblox characters you trust is worth running on
  avatar exports too (broken faces, picture sizes).
