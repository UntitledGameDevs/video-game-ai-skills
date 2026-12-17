# builder-run

A Claude Code skill that sets up and runs a builder agent for any 3D making skill.

Two agents share a build. A **builder** draws, measures and builds in Blender. Your **assistant** (Claude Code, or another) is the conductor: it sets up the run, carries notes, re-runs the checks and never builds. This skill is the conductor's job, written once, so every making skill runs it the same way.

The AI that follows the skill reads `SKILL.md`. This page is for people.

## What it does
1. Makes one run folder with everything the builder needs and nothing it must not touch.
2. Has the builder ask up to four questions before it draws anything, and passes your answers back word for word.
3. Starts the builder and resumes the same session phase by phase.
4. Sends you each ready batch as a labelled video and writes your notes down for the builder.
5. Reads the builder's command log after every run: who built, any path outside the folder, any install.

## What you need
- Claude Code or another assistant that can run commands and read pictures.
- Blender 5, FFmpeg, and Python 3 with numpy, Pillow and SciPy.
- A builder agent. We ran GPT-6.3 Astra in Codex with the SVG & 3D Design plugin. Any agent that runs Blender scripts and looks at pictures can be swapped in.

Check your machine first: `python scripts/kit_check.py --skill <the making skill> --blender <path to blender>`.

## What is in the folder
- `SKILL.md`: the steps the AI follows.
- `scripts/kit_check.py`: checks the machine, checks a run folder, and follows a skill's `calls:` line to see every called skill is installed.
- `references/starting-the-builder.md`: the start command, resuming, and how to read the log.

## What it will not do
- Decide what gets built. That is the making skill that calls it.
- Let the assistant build in place of the builder.

## Privacy
The builder sends every prompt, every file it reads and every picture it makes to its model provider. Keep the run folder free of anything you would not send them.

Back to the [3D section](../README.md).
