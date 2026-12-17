---
name: builder-run
description: Sets up and runs one builder run for a 3D making skill. Makes the run folder, has the builder ask its questions first, starts and resumes the builder agent, relays pictures and notes, and checks the builder's log after every run. Use when a making skill reaches its "start the run" step, or the user says "start the builder", "resume the run", "check the builder's log". Not for deciding what gets built; that is the calling skill.
---

# Builder run

Think of a film set. The builder is the sculptor who draws, measures and builds every piece. You, the assistant
reading this, are the runner: you set up the room, carry notes between the sculptor and the user, re-run the checks
and keep the record. The user is the director whose eye decides. The sculptor never hands the clay to the runner.

This skill is the runner's job. It is the same for every kind of model, so every making skill runs it by one line.

## Takes (from the calling skill)
- The calling skill's name. Its `calls:` line says which other skills the run needs.
- The model's name, the user's concept or idea, and the user's words so far, word for word.
- The calling skill's rules for the brief, its picture allowance, and which of its steps this run covers.
- For a partial run (one new part on an approved model): the approved model as files.

## Gives back
- The run folder, with `BRIEF.md` holding the answers and the user's verdicts, and the builder's session id.
- Every batch the builder puts in `show/`, sent to the user as a labelled video, with their notes in
  `show/NOTES.md`.
- After every run: the log check's result (who built, any path outside the folder, any install).

## Who does what
- **The builder builds** [checked after every run from its command log]. One builder session from the questions to
  the end: every picture, measure, Blender script, render, comparison and fix. It looks at every picture it makes
  before using it. We ran GPT-6.3 Astra (high reasoning effort) in Codex with the SVG & 3D Design plugin. Any agent
  that can run Blender scripts and look at the pictures it makes can be swapped in.
- **The builder reads the plugin's skill** [checked from its report and log]. The SVG & 3D Design plugin gives the
  builder a skill (instructions), not tools. Switching the plugin on is not enough: a builder left to itself writes
  its own scripts and never opens it. So every prompt starts: "Read the SVG & 3D Design plugin's skill
  (svg-3d-design) first. Say in a few lines what it tells you to do for drawing and 3D work, follow it for all of
  this run's work, and in your report say where you used it."
- **You conduct, and never build** [checked from the log]. You make the run folder, start and resume the builder,
  relay its questions and pictures to the user and the user's answers back word for word, re-run its checks on the
  files it hands back, and keep the record. You never write a build script or a shape for it, and never build a part
  yourself, even to "test an idea". An idea goes to the builder as a note.
- **The user judges** [prose]. Their eye beats any score. Nothing is uploaded anywhere without their yes.

## Rules that always hold
- **Read the 3D plugin's instructions before building, every time** [checked from the report and log]: the line
  above starts every prompt, first run and every resume.
- **The files are the memory** [prose]: every resume prompt then says "Re-read BRIEF.md, show/NOTES.md and your
  rounds notes before anything else." A long session forgets.
- **The user sees videos, never stills** [prose], labelled, for anything that turns or moves.
- **One heavy job at a time** [prose]: Blender runs, renders and batches of picture calls are memory heavy. Two side
  by side can run a machine out of memory and spoil both.
- **Nothing private goes in the run folder** [enforced by `kit_check.py --run` for secrets and settings files; the
  rest prose]: every prompt, every file the builder reads and every picture it makes goes to its model provider.
  Put nothing in the folder you would not send them, and nothing made by someone else that you may not share.

## Before you start
- The cost, told to the user before any run starts. In our runs one builder command read about 100,000 input tokens
  (most of it cached, because the session is re-read each step), and a long build ran several hundred commands: tens
  of millions of input tokens for a whole character, on the user's own plan. Start only on their go.
- The machine: `python <skill>/scripts/kit_check.py --skill <the calling skill> --blender <path to Blender 5>`, run
  with a Python that has numpy, Pillow and SciPy. Check: it ends PASS. A machine that fails is fixed before the run
  starts, never during it.

## Steps
Copy this checklist and tick it as you go. `<skill>` is this skill's folder. `<skills>` is the folder that holds it
and the other skills (your project's skill folder; inside a run folder it is `skill/`).

1. **Run folder (you).** Make one folder for the run, for example `characters/<name>/run/`, holding everything the
   builder needs and nothing it must not touch:
   - `concept/`: the user's concept art as given, never edited (empty when the run starts from an idea).
   - `skill/`: a copy of the calling skill AND every skill in its `calls:` chain, each a whole folder, without
     caches or old versions (the builder reads every file it is given and would mix an old version into this one).
   - `fixed/` (a partial run only): the approved model as files, frozen. A partial run makes only the named parts;
     everything else comes from `fixed/` and is never redrawn or rebuilt.
   - `examples/` (optional): earlier results, good and bad, each with one line on why.
   - `show/`: where the builder puts each ready batch for you (step 4).
   - `BRIEF.md`: who the model is; the user's words so far, word for word; the calling skill's rules; what is
     fixed; the picture allowance; where the report goes; and the fence, in these words: "Work only inside this
     folder. Use only the programs TOOLS.md names, by their full path. Never read or write any other path, never
     open a connection of your own, never install anything, never run git."
   - `TOOLS.md`: the full paths of the Python (with numpy, Pillow and SciPy), Blender and FFmpeg the builder may
     run. The measuring tools run with that Python, never Blender's own (it has no Pillow or SciPy).
   - `PROMPT.md`: the plugin line, then what to read in order and which steps to run.
   Check: `python <skill>/scripts/kit_check.py --run <run folder> --skill <the calling skill>` ends PASS (add
   `--partial` for a partial run); the skill copy's fingerprint (`kit_check.py --hash <run folder>/skill`) is
   written in `BRIEF.md`; the user was told the cost and what leaves their PC, and said go.

2. **Questions first (the builder, then you).** Start the builder on the folder with the prompt file
   ([starting the builder](references/starting-the-builder.md)). It reads the folder and writes
   `show/01-questions/`: up to 4 questions with 2 to 4 options each, its recommendation first, a picture where a
   picture helps, only what the concept and brief leave open, and the goal restated in 2 or 3 lines; plus anything
   the calling skill asks for here (a size, three ideas). It runs one line with the Python from `TOOLS.md`
   (`import PIL, scipy, numpy`) and reports the result. Then it stops. You put the questions to the user as they
   are and write the answers into `BRIEF.md` word for word.
   Check: every question answered, or the recommended option taken and marked so; the Python line worked; the
   session id is in `BRIEF.md`.

3. **Resume for each phase (you).** Resume the same session for the calling skill's steps, pictures and building
   in their own phases. Each resume prompt carries only what changed: the user's answers and notes word for word,
   and the steps to run.
   Check: each phase has its own prompt file and its own log.

4. **Show as you go (the builder copies, you send).** The builder copies each ready batch into `show/NN-<what>/`
   (numbered from 01) with a `READY.txt` of one plain line, and carries on without waiting. You watch `show/`, send
   each batch to the user as a labelled video, and write their notes word for word into `show/NOTES.md`, which the
   builder reads between rounds. You are the second eye on every compare picture: a fault you see goes back as a
   NOTE (what, which side, where), never as a fix.
   Check: every `READY.txt` batch was sent; every note the user gave is in `NOTES.md`.

5. **After every run (you).** Read the run's log ([starting the builder](references/starting-the-builder.md), "After
   it ends") for: who built (every Blender command is the builder's); any path outside the run folder other than the
   programs in `TOOLS.md`, and any connection it opened itself; any install (pip, npm, a download); that it read the
   plugin's skill, and its report says where it used it. Then check its report against its files, and the skill
   copy's fingerprint against `BRIEF.md`.
   Check: no path outside, no connection, no install (any of these: stop and tell the user before the next round);
   every picture, film and score the report claims is there; the fingerprint matches.

## Done means
- The run folder passed `kit_check.py --run`; the user knew the cost and what leaves their PC, and said go.
- Every question was answered and every note relayed word for word; every batch was sent as a video.
- Every run's log was checked: the builder built every part, you built none, nothing left the folder.

Report lines for the calling skill's report:
```
Builder: <model, effort, app, plugin> (plugin used for: <where>)   Conductor: <you>
Questions: <n> asked, <n> answered by the user
Runs: <n> (<phases>); log checks <pass / what was found>
```

## Gotchas
- **The plugin must be named in every prompt.** A builder had the 3D plugin switched on in every run and never
  opened its skill, because no prompt said to. Ask for it by name and check the log and the report for it.
- **You never take the builder's seat.** A conductor that "just fixes one thing" leaves a model nobody can rebuild
  from the run's own files, and the log no longer shows who made what. Feedback goes back as a note.
- **A sandbox setting is not a wall.** A "workspace-write" sandbox stopped the builder writing outside its folder,
  and it could still read other folders. So the fence is the brief's words plus your log check.
- **Check the kit before the first picture.** A run found a missing tool and a Python without Pillow only when it
  reached those steps, and wrote stand-ins on the spot. `kit_check.py` first, every called skill copied whole.
- **Pipe the prompt as UTF-8.** On Windows PowerShell 5.1 every non-ASCII character in a piped prompt arrives as
  "?" unless `$OutputEncoding` is set to UTF-8 first.

## Example
A voxel creature run, from an idea. The calling skill is `voxel-from-drawings`.
```
python <skill>/scripts/kit_check.py --skill voxel-from-drawings --blender "C:/Program Files/Blender Foundation/Blender 5.0/blender.exe"
python <skill>/scripts/kit_check.py --run characters/storm-dragon/run --skill voxel-from-drawings
```
The second command lists `skill/voxel-from-drawings/SKILL.md` and each skill it calls, then PASS. The builder asks
its four questions (the first is the idea itself, three to choose from), the user answers, and the run resumes for
the views, the build, the moves and the export, each phase its own prompt and log. The report lines:
```
Builder: GPT-6.3 Astra, high, Codex, SVG & 3D Design plugin (plugin used for: the concept views and the build)   Conductor: Claude
Questions: 4 asked, 4 answered by the user
Runs: 5 (questions, views, build, moves, export); log checks pass
```

## Limits and hand-offs
- What gets built, in what order, and how it is judged: the calling skill.
- The start command in the reference page is Codex's. Another builder agent needs its own, with the same folder,
  the same prompt files and the same log check.
