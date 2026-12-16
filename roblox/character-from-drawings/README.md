# Character from drawings

A Claude Code skill that turns one character concept (a picture or a short video) into a blocky Roblox avatar, R15
and R6, part by part. This is **version 2, with the lessons learned since**: the version shown in our video, with
the fixes we found after running it.

The AI that follows the skill reads `SKILL.md`. This page is for people.

## What it does
Roblox builds every avatar from parts on joints, so the skill does the same:
1. Reads the concept and writes a brief, with a colour sampled for every material.
2. Draws the whole character in four views, one picture per view, checked to agree with each other.
3. Splits it into Roblox's parts and pieces, and draws a concept sheet for every one.
4. Measures every size against Roblox's own rigs.
5. Builds each part alone in Blender by script, checks it against its sheet, and gives the hard pieces (hair, a hat)
   their own close-up check.
6. Assembles R15 and R6 on Roblox's joints, checks the whole against the concept, plays your animations, paints,
   exports, and films every version.

Two agents share the work. A **builder** (we ran GPT-6.3 Astra in Codex with the SVG & 3D Design plugin) draws,
builds and fixes. Your **assistant** (Claude Code, or another) sets up the run, carries notes, re-runs the checks and
never builds. You judge every step on film.

## What you need
- Claude Code or another assistant that can run commands and read pictures.
- Blender 5.
- Python 3 with numpy, Pillow and SciPy (for the measuring tools).
- FFmpeg.
- For the builder: Codex with GPT-6.3 Astra and the SVG & 3D Design plugin, and a plan that can pay for it. Our
  runs read tens of millions of input tokens each, mostly cached. You can swap in any agent that runs Blender
  scripts and looks at pictures, if you prefer: ours was built with Astra.
- An image tool the builder can call for the concept views (we used the builder's own image generation).
- Your own animations to test with, and your own way to paint UV textures.

Check your machine first: `python scripts/kit_check.py --blender <path to blender>`.

## What is in the folder
- `SKILL.md`: the steps the AI follows.
- `scripts/`: the tools. Measuring tools run with your Python; `sheet_cameras.py`, `clay_muscles.py`,
  `hair_masks.py` and `turn_film.py` run inside Blender.
- `references/`: the body styles and material rows with their pictures, the Roblox style rules, the hair, muscle
  and detail methods, how to read a drawing for sculpture, and Roblox's default rig sizes (`standard-rigs.json`).

## What it will not do
- Upload anything to your Roblox account without your yes.
- Let the assistant build parts in place of the builder.
- Paint textures for you (no paint tool ships), make or fit animations, or optimise meshes. Those are yours.
- Build props, vehicles, non-humanoid creatures or realistic characters.

## Safety
The builder runs commands on your machine, and its prompts and pictures go to its model provider. Give it one run
folder, tell it to stay inside, and read its command log after every run (the skill says what to look for).

## What it has made
Version 2 took one muscular blocky character from a single concept all the way through:
- 22 part sheets drawn, one for every Roblox part and attached piece.
- R15 and R6 built from the same parts, painted through UVs, exported and reopened in Blender.
- Hair rebuilt lock by lock from its own sheet, and ten animation plays checked on both rigs.

Every rule and tool in the folder comes from running it for real: the clay form check, the body styles, flat
contact patches, the place check and the up-close hair step.
