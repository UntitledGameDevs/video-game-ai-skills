# voxel-from-drawings

A Claude Code skill that turns one idea or one drawing into a finished creature for a Roblox game, in the chunky style of the pets in popular Roblox simulator games. A boss, a monster, a pet, a caster, any body shape.

The creature is built in Blender from 60 to 160 named chunky parts (faceted blocks, tubes, rings, blades), each one flat colour, glowing where it should, rigged with its own bones, and animated (an idle, a move, a signature attack) as it would play in a game. "Voxel" here is the style, not a grid of tiny cubes.

## How it works
1. You give an idea (or a drawing). The builder asks up to four questions first.
2. It draws the creature one view per picture (side, front, back, three-quarter) in a simple pose. A small tool checks the views show the same creature. You approve them before anything is built.
3. It reads the drawing like a blueprint: the height of every landmark, the widths and depths, the parts list from big to small, the colours.
4. It writes its own small Blender kit and builds big parts first, then limbs, then fingers, claws, fangs and the face.
5. It renders four views, compares them with the drawing, fixes everything in one polish pass, and stops.
6. It rigs the creature, makes the moves, exports one file light enough for Roblox, and lays a stud texture over it.

Claude runs the show: it sets up the run folder, starts the builder, passes your answers along, and checks the builder's work and log. Claude never builds the model itself. You judge every step on videos.

## The skills it runs
This skill holds what is the creature's own: the chunky style and the build. The jobs it shares with other making skills are skills of their own, and each is one step here. Install them beside this one:

- [builder-run](../../3d/builder-run/README.md): the run folder, the questions, starting the builder, the log check.
- [concept-views](../../3d/concept-views/README.md): the views and the sheet read.
- [model-check](../../3d/model-check/README.md): the polish pass.
- [rig-and-moves](../rig-and-moves/README.md): the bones and the moves.
- [roblox-export](../roblox-export/README.md): the file for Roblox.
- [studify](../studify/README.md): the studs.

## What you need
- Claude Code (or another assistant that can follow a skill file).
- Blender 5.
- Python 3 with numpy, Pillow and SciPy. `voxel_check.py` itself uses only the standard library.
- FFmpeg, to make videos from rendered frames.
- The builder: Codex with GPT-6.3 Astra and the SVG & 3D Design plugin. You can use any agent that can run Blender scripts and look at pictures instead.
- Enough model allowance for a long run: a full build can be several hundred builder commands.

## What is in the folder
- `SKILL.md`: the style rules and the steps.
- `scripts/voxel_check.py`: checks an exported .glb for the style (part count, names, flat colours). The triangle check is roblox-export's.

## What it will not do
- It does not make Roblox avatars (R15 or R6), props, buildings or terrain.
- It does not upload anything or import into Roblox Studio. That is your step.
- It does not make gameplay (following, attacking, AI).
- It does not use a library of moves: each creature's moves are made for it.
- It does not loop on fixes: one polish pass, then it stops and lists what is still off.

## What it has made
Two creatures, both from an idea, both built by GPT-6.3 Astra in Codex with the SVG & 3D Design plugin:
- A storm dragon boss: 156 parts, 21 colours, 17,384 triangles, rigged, with an idle, a walk, a jaw opening and a fireball move (the fire is a separate effect from a mouth socket), plus a studded copy.
- A phone snail pet: 126 parts, 24 colours, 9,572 triangles, in one build and one polish pass.

## Privacy
The builder sends every prompt, every file it reads and every picture it makes to its model provider. Keep the run folder free of anything you would not send them.

Back to the [Roblox section](../README.md).
