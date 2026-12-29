<!-- For people. The AI follows SKILL.md, never this page. Describes SKILL.md sha256:dd8ad0af30a8 -->
# vfx-craft

A Claude Code skill that makes any effect look good in any style, built from real 3D shapes that wear their own pictures.

A cook's method, not a menu. What the effect is changes every time. The method (prepare, block in, layer, time, taste against the photo) does not.

The AI that follows the skill reads `SKILL.md`. This page is for people.

## What it does
1. Draws each key moment of the effect from the effect's own camera, before anything is built.
2. Writes down the action: where it starts, its path, its reach, its impact, and what the viewer must still see.
3. For a whole move, stages and paces it, then draws a board of the story, one picture a beat, for your yes before anything is built.
4. Lists every layer of every key moment, with the second it is born and the second it is gone.
5. Blocks every mass in plain grey 3D first, and looks at it from five sides.
6. Gives each colour its own shape and each part its own timing.
7. Puts a picture made for its job on every mesh.
8. Animates it with a new drawing every frame.
9. Films it, holds each drawing beside the film at the same second, and measures it frame by frame.
10. Films it all the way round, so nothing thins out from the side.
11. Hands over the film with every fail named and one next fix.

## What you get
| You give it | You get back |
|---|---|
| The effect you want, in a sentence, and its style | A drawing of each key moment from the effect's own camera |
| | For a whole move: a board of the story, one picture a beat, for your yes before anything is built |
| The moment it plays on (a landing, a punch, a spell) | The grey 3D shapes, seen from every side, before any colour |
| The camera it is seen from, or a video to match | The finished effect on film, each drawing beside it at the same second |
| | A film that goes all the way round it |
| | The checks, with every fail named, and one next fix |

## What you need
- A picture tool your assistant can call, for the concepts and the pictures on the meshes. None ships here.
- A 3D program, such as Blender 5, for the closed shapes.
- A film tool, such as ffmpeg, for cutting a film into frames and measuring it.
- For Roblox work: Roblox Studio, and an assistant connected to it through Roblox's own Studio MCP server.

The skill says what to do when one of these is missing.

## The skills it calls
- [roblox-studio](../roblox-studio/README.md) for every Studio step of the Roblox port.

## What is in the folder
- `SKILL.md`: the steps the AI follows.
- `references/stage-and-frame.md`: how a whole move is staged, paced and held together (light and dark, shape, story and time, the camera).
- `references/kinds.md`: advice for each kind of effect (auras, beams, bolts, ice and water, slashes, blasts, vortexes, glows, smoke, fire and skies).
- `references/pictures.md`: making, choosing and placing pictures on meshes.
- `references/judging.md`: how to line up, measure and step through a take.
- `references/checks.md`: the measured checks, each with its number and what a fail looks like.
- `references/roblox.md`: the Roblox port.

## How to install
1. Download this repo, or just this folder.
2. Copy the `vfx-craft` folder into `.claude/skills/` in your project.
3. Copy the skills it calls beside it.
4. Start a new chat in the project and ask for the job in plain words.

## What it will not do
- Choose the effect, its story, its style or its colours. Those are yours.
- Put the effect into your game. That is the game's job.
- Upload a mesh or a picture. Uploading is your own step, on your own account.
- Ship pictures or packs. Every picture is made for the job or brought by you.

Back to the [Roblox section](../README.md).
