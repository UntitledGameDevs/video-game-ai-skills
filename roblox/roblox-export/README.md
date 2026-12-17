# roblox-export

A Claude Code skill that exports a finished 3D model from Blender for Roblox.

The last door out of Blender. Roblox refuses a mesh over its triangle limit, and the file you checked must be the file you ship.

The AI that follows the skill reads `SKILL.md`. This page is for people.

## What it does
1. Splits the model into one mesh per part or per bone group, each named for what it is.
2. Exports one file per rig, with its bones and moves.
3. Counts every mesh's triangles against Roblox's limit.
4. Reopens each file in a clean Blender scene to prove it loads with the same counts.

## What you need
- A finished, rigged model in Blender 5.
- Python 3. The check uses only the standard library.

## What is in the folder
- `SKILL.md`: the steps the AI follows.
- `scripts/export_check.py`: reads a .glb and checks every mesh against the triangle limit.

## What it will not do
- Import or upload anything into Roblox Studio. That is your step, on your yes.
- Make lighter detail levels. The export is the model as built.

Back to the [Roblox section](../README.md).
