---
name: roblox-dev-short
description: Makes a finished upright Short from one sentence. Typed AI prompts build a Roblox-style scene around a moving player, animated in Blender, with sound and the prompt panel on top. Use when the user says "make a Short where I ...", "roblox dev short", "prompt Short" or "turn this idea into a Short". Not for a narrated Short, a live Studio recording or a playable game.
calls: concept-views, character-from-drawings, voxel-from-drawings, builder-run, roblox-export, studify
---

# Roblox Dev Short

One sentence in ("I build a sky railway and race a runaway storm"), a finished Short out. The player types about
eight short commands, and each one visibly changes the world around them, in a real 3D level with a game camera, to a
payoff pose and an end card. The film is an edited Blender animation; the typed panel, the keys and the end card are
drawn on top by this skill's tools. Think of a stop-motion short about a video game: everything is made ahead and
timed to the frame.

## Takes
- One concept sentence from the user, plus anything they have already decided (cast, look, length, the end card's
  words, a reference video).
- A project folder for this Short (never inside this skill's folder).

## Gives back
- `short-v<n>.mp4`: 1080 x 1920, 60 fps, H.264 with 48 kHz stereo AAC, at the plan's loudness.
- Beside it: the clean picture with no panel, the half-second flipbook and contact sheet, the audit file, the sound
  stems and their levels, `film.json`, the Blender scene, and a short note of how the film was made.

## Rules that always hold
- **One sentence is enough** [prose]: supply every missing creative choice yourself, record it in the project, and
  ask only for a choice that changes the whole film or an approval the user has asked to give.
- **Every major change has a typed command before it** [enforced by `short.py plan`: each prompt needs its visible
  result, and prompts cannot overlap].
- **Never state a live build, a build time or a capture that did not happen** [enforced by `short.py plan`: a
  title, subtitle, headline or card line that names a time, "live" or "real time" is refused unless `film.json` gives
  the `claim_source` that proves it; the rest prose, step 10]. The plain fact is "animated in Blender from typed
  prompts".
- **Original characters and sounds** [prose]: a famous character only as fan art in your own build, with no show
  logos or lines; never a show's own audio; every sound original or cleared, its source logged.
- **Everything readable inside the phone's safe box** [enforced by `panel.py`: the prompt panel and the end card sit
  in x 60 to 930, y 210 to 1460; the app's own title and buttons cover the rest].
- **No dialogue in the first 1.5 seconds** [prose]: if the Short has a voice, the first word lands at 1.5 s or later.
- **The plan's loudness, nothing louder** [enforced by `audio.py mix`, which sets the mix to `lufs` and refuses peaks
  over -1.5 dBFS, and by `short.py audit`, which fails outside 1 LU].
- **Each called skill is run, not named** [prose]: a step that calls a skill reads that skill and does its steps
  and checks. A skill this machine does not have is said to be missing.
- **New versions, never overwrites** [enforced by `audio.py` and `short.py`, which refuse an output that exists]:
  freeze what the user liked, change one thing, compare with the accepted version.
- **Nothing is published, uploaded or sent** without the user's word [prose].

## Before you start
- Python 3.10 or newer with Pillow 10 or newer and NumPy.
- FFmpeg and FFprobe. Set `FFMPEG` and `FFPROBE` to the programs if they are not on the path.
- Blender 5.
- A bold sans font. Set `SHORT_FONT` and `SHORT_DISPLAY_FONT` to font files to keep the look the same on every
  machine.
- The skills on the `calls:` line, installed beside this one.

## Steps
Paths: `<skill>` is this skill's folder, `<scripts>` its `scripts/` folder.
Copy this checklist and tick it as you go.

1. **Start the project.** Make a folder for this Short; read the user's latest decisions; write the concept, cast,
   look, palette, camera rule and every choice you made into `decisions.md` there.
   Check: the folder exists outside `<skill>`, and `decisions.md` has the concept in the user's words.
2. **Write the commands.** Read [direction](references/direction.md). Picture the last image first; copy
   [the worked plan](references/sky-rail.json) into the project as `film.json` and replace every line, result, beat,
   cast entry and interaction with this concept's own. Set `frames` (on a half second), `outro` (equal to `frames`
   for no end card), `lufs` (-14 unless the channel has its own level), and the end card's words or none.
   No time or "live" on screen unless it is true and `claim_source` says where it is proven.
   Check: every prompt reads on mute as a thing a player would type, and its `result` is something seen on screen.
3. **Plan the timing.** Run `python <scripts>/short.py plan film.json`.
   Check: it prints the prompt and key counts; open `layout.png` and read every panel: no word cut, the end card
   readable. If it refuses a prompt: shorten it or give it a longer type window, and run it again.
4. **Design the cast.** Read [cast and interactions](references/cast.md). Run `concept-views` with each actor's and
   form's concept (one view per picture, sheet assembled after). Show the sheets together if the user asked to
   approve designs; otherwise pick, and write the pick in `decisions.md`.
   Check: every actor in `film.json`'s `cast` has a chosen sheet.
5. **Build each actor.** A blocky person: run `character-from-drawings` with its sheet. A chunky creature: run
   `voxel-from-drawings` with its sheet. A prop, vehicle or piece of the level: run `builder-run` with the sheet and
   the size table. Each making skill brings its own checks, polish, paint and rig through its own calls.
   Check: each model passed its own skill's checks, and every form of an actor shares one identity and one rig.
6. **Block the film.** In Blender, build the level and the follow camera, and animate at low size with the full frame
   count (portrait, 60 fps, constant frame rate). Read [direction](references/direction.md) "Animate like a game";
   `scripts/motion.py` gives foot, stopping and surface targets. Then run
   `python <scripts>/short.py board film.json blocking.mp4`.
   Check: open `blocking-board/contact.jpg` and every `contact-NN.png` with its row in `checks.csv`; feet stay
   planted (`motion.pin_error` under 0.02 stud), nothing passes through anything, every command's result shows after
   its line. Fix the source and board it again until all hold.
7. **Render the picture.** Add the effects (direction, "Make the effects explain the motion"), then render the clean
   picture: 1080 x 1920, 60 fps, the exact frame count, no panel, no text.
   Check: `short.py board film.json clean.mp4` runs, and no effect hides the action at phone size.
8. **Make the sound.** Full-length 48 kHz stereo stems (music, foley, air, interface, anything else), frame `f` at
   sample `800*f`. Typing: `python <scripts>/audio.py keys film.json keys.wav` (add `--samples <folder>` for recorded
   keys). Write `levels.json`, gains as volume multipliers for the stems you made, e.g.
   `{"master_db": 0, "stems": {"keys.wav": 0.12, "music.wav": 1.0, "foley.wav": 1.0, "air.wav": 1.0}}`, and run
   `python <scripts>/audio.py mix film.json levels.json mix.wav`.
   Check: it prints `Mix <n> -> <lufs> LUFS` and no error; the typing sits under the action when you listen.
9. **Finish and audit.** Run `python <scripts>/short.py finish film.json clean.mp4 mix.wav short-v1.mp4`, then
   `python <scripts>/short.py audit film.json short-v1.mp4` and `python <scripts>/short.py board film.json short-v1.mp4`.
   Check: the audit passes (every key typed, text match over 0.90, loudness within 1 LU, peaks under -1 dBTP).
10. **Watch it as a viewer and write the note.** Watch the whole mp4 at phone size with sound, then the contact and
    the half second around it frame by frame. Write `NOTE.md`: how the film was made, what each check covered, and
    the source of every sound.
    Check: no sliding feet, no early result, no unreadable silhouette; the note names the method and makes no live
    or real-time claim.
11. **Game files, only if asked.** Run `roblox-export` with the finished models, then run `studify` with the export
    if the user wants studs.
    Check: the export reopens; any Studio claim is from Studio playback you watched.
12. **Hand it over.** The mp4 first, then the clean picture, the flipbook and the note. Nothing posted.
    Check: the user has the mp4; nothing was uploaded.

For a small revision: freeze everything the user liked, change the one source or stem, rebuild only what depends on
it, save a new version name. An audio-only change:
`python <scripts>/audio.py remux short-v1.mp4 mix-v2.wav short-v2.mp4` keeps the picture byte for byte; audit it
again.

## Done means
The audit passed, the Short was watched through as a viewer, the note is written, and the user has the mp4. Report
in exactly this shape:
```
Short: <concept> (<s> s, <n> prompts, <n> keys)
Final: <folder>/short-v<n>.mp4 (1080 x 1920, 60 fps, <lufs> LUFS)
Audit: PASS (text match <n> at worst, frame <n>)
Cast: <actor: skill that built it, ...>
Made ahead: <what the note says>
Not checked: <list, or "nothing">
Open for you: <anything the user must decide, or "nothing">
```
A run that stops at a failed check says which check, what it showed, and "Final: not made".

## Gotchas
- A panel placed by eye on a bare frame lands under the app's own title and buttons -> the panel and card are placed
  from one safe box in `panel.py`, and the audit reads the same constants.
- A quiet mix can pass a clipping-only check -> `lufs` is in the plan, the mixer sets it, the audit enforces it.
- The synthesized keys at a gain of 0.5 clip at -14 LUFS -> start the keys near 0.12 and raise the other stems.
- An emoji in a prompt types as an empty box -> the panel font has no emoji, so `plan` refuses symbols and emoji.
- `plan` refuses a prompt with no `result` -> write what the viewer sees for every command, the last one included.
- A half-second board can miss the frame a part changes owner -> `board` also cuts a strip around every interaction's
  contact frame; read those, not only the contact sheet.

## Example
The worked plan, [sky-rail.json](references/sky-rail.json): "I build a sky railway and race a runaway storm", 40 s,
8 prompts, 5 actors and 5 interactions. What the tools print on it:
```
> python <scripts>/short.py plan film.json
8 prompts, 234 keys, 80 half-second frames
> python <scripts>/audio.py mix film.json levels.json mix.wav
Mix ... -> -14.0 LUFS, sample peak ... dBFS
> python <scripts>/short.py audit film.json short-v1.mp4
... 'typed': 234 ... 'worst_text_iou_frame': [0.994, 126] ... 'integrated_lufs': '-14.04' ...
```
And the report:
```
Short: I build a sky railway and race a runaway storm (40 s, 8 prompts, 234 keys)
Final: sky-rail/short-v1.mp4 (1080 x 1920, 60 fps, -14.04 LUFS)
Audit: PASS (text match 0.994 at worst, frame 126)
```

## Limits and hand-offs
- Makes the film, not a game: game files only through `roblox-export`.
- A live, recorded build in Studio and a narrated Short are other jobs.
- Loudness: the default is the common Shorts level, -14 LUFS; a channel with its own level sets `lufs` in its own
  `film.json`.
- The panel is drawn at 1080 x 1920 and 60 fps only.
- Fonts: the panel needs a bold sans with the prompt's letters; symbols and emoji are refused.
