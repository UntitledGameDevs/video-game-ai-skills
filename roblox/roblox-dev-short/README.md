# roblox-dev-short

A Claude Code skill that turns one sentence into a finished upright Short: a player types short commands, and each one changes the Roblox-style world around them.

Think of a stop-motion film about a video game. Every shot is animated ahead of time in Blender, then the typing panel, the keyboard sounds and the end card are laid on top, timed to the frame.

The AI that follows the skill reads `SKILL.md`. This page is for people.

| You give it | You get back |
|---|---|
| One sentence, like "I build a sky railway and race a runaway storm" | A 1080 x 1920, 60 fps mp4, its clean picture, a half-second flipbook, the sound stems, the Blender scene and a note of how it was made |

## What it does
1. Writes about eight commands a player would type, each with what the viewer sees, and plans the timing to the frame.
2. Designs the cast and builds each actor with the making skills: a blocky person, a chunky creature, or a prop or piece of the level.
3. Blocks the film in Blender, checks every contact frame by frame, adds the effects and renders the clean picture.
4. Makes the sound, types the panel on top, and audits the result: every key, the text, the loudness.
5. Watches it through as a viewer and hands you the mp4. Nothing is posted.

## What you need
- Python 3.10 or newer with Pillow and NumPy.
- FFmpeg and FFprobe.
- Blender 5.
- A bold sans font.
- The skills it runs, installed beside it: [concept-views](../../3d/concept-views/README.md), [character-from-drawings](../character-from-drawings/README.md), [voxel-from-drawings](../voxel-from-drawings/README.md), [builder-run](../../3d/builder-run/README.md), and [roblox-export](../roblox-export/README.md) and [studify](../studify/README.md) if you want game files.

## What is in the folder
- `SKILL.md`: the steps the AI follows.
- `references/direction.md`: how to direct, time and animate the film.
- `references/cast.md`: how to plan and check several actors touching and handing things over.
- `references/sky-rail.json`: the worked plan to copy.
- `scripts/short.py`: plans the timing, finishes the video, makes review boards and audits the result.
- `scripts/panel.py`: draws the typing panel, title and end card inside the phone's safe box.
- `scripts/audio.py`: the keyboard track, the mix at the plan's loudness, and audio-only revisions.
- `scripts/motion.py`: foot, stopping and surface targets for a Blender build.

## What it will not do
- Claim a live build, a build time or a capture that did not happen.
- Use a show's own audio, logos or lines.
- Make a playable game or record a live Studio build.
- Publish or upload anything.

Back to the [Roblox section](../README.md).
