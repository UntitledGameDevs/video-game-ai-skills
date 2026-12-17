# rig-and-moves

A Claude Code skill that rigs a built Roblox model and checks it moving.

A model is not done until it moves. A rig shows what a drawing cannot: a piece that floats, a cloth that tears, a jaw that cannot open.

The AI that follows the skill reads `SKILL.md`. This page is for people.

## What it does
1. Rigs the model one of two ways: Roblox R15 and R6 for avatars, on Roblox's own joint points, or the model's own bones for creatures of any shape.
2. Plays the moves: your own animations on both avatar rigs, or an idle, a move cycle and a signature move keyed for the creature.
3. Films every move as if in the game: a grey baseplate, a game-height camera, each move played two or three times.
4. Fixes what breaks in the rig, the pivot or the cloth split, never by changing a shape away from its drawing.

## What you need
- A making skill that calls it, and [builder-run](../../3d/builder-run/README.md).
- Blender 5, FFmpeg and Python 3.
- For avatars: your own animations to test with.

## What is in the folder
- `SKILL.md`: the steps the AI follows.
- `scripts/rig_points.py`: Roblox's own part sizes and joint points for R15 and R6, scaled by the body scales.
- `references/standard-rigs.json`: Roblox's default R15 and R6 rigs, measured in Roblox Studio.

## What it will not do
- Ship animations, or fit moves to a character's shape. Play your own.
- Make gameplay (following, attacking, AI).

Back to the [Roblox section](../README.md).
