# Character from drawings

A Claude Code skill that turns one character concept (a picture or a short video) into a blocky Roblox avatar, R15 and R6, part by part.

The AI that follows the skill reads `SKILL.md`. This page is for people.

## What it does
Roblox builds every avatar from parts on joints, so the skill does the same:
1. Reads the concept and writes a brief, with a colour sampled for every material.
2. Draws the whole character in four views, one picture per view, checked to agree with each other.
3. Splits it into Roblox's parts and pieces, and draws a concept sheet for every one.
4. Measures every size against Roblox's own rigs.
5. Builds each part alone in Blender by script and checks it against its sheet.
6. Polishes the hard pieces up close: hair, muscles, a hat.
7. Assembles R15 and R6 on Roblox's joints, plays your animations, checks the whole against the concept, paints, and exports.

Two agents share the work. A **builder** (we ran GPT-6.3 Astra in Codex with the SVG & 3D Design plugin) draws, builds and fixes. Your **assistant** (Claude Code, or another) sets up the run, carries notes, re-runs the checks and never builds. You judge every step on film.

## The skills it runs
This skill holds what is the character's own: the Roblox look, the part map, the sizes and the build. The jobs it shares with other making skills are skills of their own, and each is one step here. Install them beside this one:

- [builder-run](../../3d/builder-run/README.md): the run folder, the questions, starting the builder, the log check.
- [concept-views](../../3d/concept-views/README.md): the views and the part sheets.
- [model-check](../../3d/model-check/README.md): each part against its sheet, and the whole against the concept.
- [detail-polish](../../3d/detail-polish/README.md): hair, muscles and small details.
- [uv-paint](../../3d/uv-paint/README.md): the paint, through each part's UV map.
- [rig-and-moves](../rig-and-moves/README.md): R15 and R6, and your animations on both.
- [roblox-export](../roblox-export/README.md): the files for Roblox.
- [studify](../studify/README.md): studs, when you ask for them.

## What you need
- Claude Code or another assistant that can run commands and read pictures.
- Blender 5.
- Python 3 with numpy, Pillow and SciPy (for the measuring tools).
- FFmpeg.
- For the builder: Codex with GPT-6.3 Astra and the SVG & 3D Design plugin, and a plan that can pay for it. Our runs read tens of millions of input tokens each, mostly cached. You can swap in any agent that runs Blender scripts and looks at pictures.
- An image tool the builder can call for the concept views (we used the builder's own image generation).
- Your own animations to test with.

Check your machine first, with the skills installed beside each other: `python <skills>/builder-run/scripts/kit_check.py --skill character-from-drawings --blender <path to blender>`.

## What is in the folder
- `SKILL.md`: the steps the AI follows.
- `scripts/body_style.py` and `contact_edges.py`: measure a body block's style and where it must stay flat.
- `references/`: the body styles and material rows with their pictures, and the Roblox style rules.

## What it will not do
- Upload anything to your Roblox account without your yes.
- Let the assistant build parts in place of the builder.
- Make or fit animations, or optimise meshes. Those are yours.
- Build props, vehicles, non-humanoid creatures or realistic characters.

## Safety
The builder runs commands on your machine, and its prompts and pictures go to its model provider. Give it one run folder, tell it to stay inside, and read its command log after every run (builder-run says what to look for).

## What it has made
One muscular blocky character taken from a single concept all the way through:
- 22 part sheets drawn, one for every Roblox part and attached piece.
- R15 and R6 built from the same parts, painted through UVs, exported and reopened in Blender.
- Hair rebuilt lock by lock from its own sheet, and animation plays checked on both rigs.

Every rule and tool comes from running it for real: the clay form check, the body styles, flat contact patches, the place check and the up-close hair step.

Back to the [Roblox section](../README.md).
