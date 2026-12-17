# Changelog

What changed in this repo, newest first.

## Unreleased

- The shared jobs are their own skills now. New in `3d/`: `builder-run`, `concept-views`, `model-check`, `detail-polish`. New in `roblox/`: `rig-and-moves`, `roblox-export`, `studify`.
- `roblox/character-from-drawings` and `roblox/voxel-from-drawings` now hold their own steps and run the shared skills by name. Each names the skills it runs on a `calls:` line.
- The tools moved with their jobs, each into its skill's `scripts/` folder. `kit_check.py` follows a skill's `calls:` line and checks every called skill is installed.
- A new `3d/` section page.
- Added `roblox/character-from-drawings` and `roblox/voxel-from-drawings`.
- The repo's front page, licence, and the Roblox section.
