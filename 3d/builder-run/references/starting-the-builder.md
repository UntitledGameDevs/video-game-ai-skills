# Starting the builder, resuming it, and reading its log

Read this when you start or resume a builder (builder-run, steps 2, 3 and 5). The builder works in one run folder
and nowhere else.

## The prompt file
`PROMPT.md`, later `PROMPT-<next>.md`, says which steps to run and where to stop. Every prompt starts: "Read the SVG
& 3D Design plugin's skill (svg-3d-design) first. Say in a few lines what it tells you to do for drawing and 3D
work, follow it for all of this run's work, and in your report say where you used it." Every later prompt then adds:
"Re-read BRIEF.md, show/NOTES.md and your rounds notes before anything else."

## Start it
With Codex, the command we ran looked like this (check the flags against `codex exec --help` for your version; the
plugin can also be turned on in Codex's own settings):
```
codex exec --json --skip-git-repo-check --cd <run folder> -m gpt-6.3-astra \
  -c model_reasoning_effort="high" -c sandbox_mode="workspace-write" -c approval_policy="never" \
  -c 'plugins."svg-3d-design@openai-curated-remote".enabled=true' \
  -o <run folder>/last-main.md - < <run folder>/PROMPT.md > <run folder>/codex-main.jsonl
```
The first line of the log names the session (`thread.started`); write its id into `BRIEF.md`.

On Windows PowerShell 5.1, pipe the prompt as UTF-8 (set `$OutputEncoding` to UTF-8 first), or every non-ASCII
character arrives as "?".

## Resume it
Later rounds resume the same session with `codex exec resume <session id> ...` and the next prompt file, with a new
log name each time. If a resume fails, a fresh session on the same folder works, because the state is in files.

Pictures and building run in their own phases. During build phases you may turn picture making off if your Codex
allows it (`--disable image_generation`), so a build cannot spend the picture allowance.

## What you are agreeing to
- **What it may read: only the run folder.** Say so in `BRIEF.md`. A "workspace-write" sandbox stops it WRITING
  outside the folder, but on most setups it can still READ other folders. So staying in the folder is the brief's
  words plus your log check, not a wall.
- **What leaves your PC:** every prompt, every file the builder reads and every picture it makes or looks at goes
  to its model provider (for Codex, OpenAI). Do not put anything in the run folder you would not send them.
- **What it costs:** tell the user before starting, and start only on their go (builder-run, "Before you start").

## After it ends
Read the log (`codex-<tag>.jsonl`, one JSON event a line; the commands are items of type `command_execution`) for:
- who built: every Blender command is the builder's, none is yours;
- any path outside the run folder (other than the programs named in `TOOLS.md`), and any network connection it
  opened itself;
- any install (`pip`, `npm`, a download);
- that it read the plugin's skill, and its report says where it used it.

Any path outside, connection or install: stop and tell the user before the next round. Then check its last message
(`last-<tag>.md`) against the files: every picture, film and score it claims is there. Then check the skill copy's
fingerprint is unchanged (`kit_check.py --hash <run folder>/skill` against the one in `BRIEF.md`).
