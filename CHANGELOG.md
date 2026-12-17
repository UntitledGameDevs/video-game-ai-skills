# Changelog

What changed in this repo, newest first.

## Unreleased

- New in `roblox/`: `roblox-studio`. Connecting Claude or Codex to Roblox Studio's own MCP server, and the safe way to work there: your own window by exact name, one copy, Luau that returns its answer, pictures read and counted, effects judged from a recording, and no publishing.
- New in `roblox/`: `roblox-dev-short`. One sentence in, a finished upright Short out: the prompt plan, the typing panel inside the phone's safe box, the keyboard track, the mix at a set loudness, and an audit of every key, the text and the level.
- New in `3d/`: `uv-paint`, the paint as its own skill. Twelve checked steps and their tools: the template and edge guide, the ring test, the record of every picture call, the colour grades, the wire over the painting, the photographs on the model, and the bump and finish maps.
- `roblox/character-from-drawings` runs `uv-paint` at its paint step.
- The shared jobs are their own skills now. New in `3d/`: `builder-run`, `concept-views`, `model-check`, `detail-polish`. New in `roblox/`: `rig-and-moves`, `roblox-export`, `studify`.
- `roblox/character-from-drawings` and `roblox/voxel-from-drawings` now hold their own steps and run the shared skills by name. Each names the skills it runs on a `calls:` line.
- The tools moved with their jobs, each into its skill's `scripts/` folder. `kit_check.py` follows a skill's `calls:` line and checks every called skill is installed.
- A new `3d/` section page.
- Added `roblox/character-from-drawings` and `roblox/voxel-from-drawings`.
- The repo's front page, licence, and the Roblox section.
