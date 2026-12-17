---
name: uv-paint
description: Paints any 3D model through its UV map in twelve checked steps. The flat pattern is checked before any paint, the painter is told what each piece is and where its edges are, and the painting is checked back on the model. Use when a model-making skill reaches its paint step, or the user says "paint it", "texture it", "uv map it", "the texture is stretched", "the paint missed a piece". Not for building or unwrapping the model; that is the calling skill's build.
---

# Paint a 3D model through its UV map

A finished, unwrapped model goes in. Out comes the same model painted, with a record of every picture call and a
picture row the user can judge.

**The picture to hold in your head: a sewing pattern.** A model's skin is cut open and laid flat on one sheet (its UV
map). The painter, an image model, only ever sees that flat sheet. So the pattern is checked for faults BEFORE any
paint, the painter is told exactly what each piece is and where its edges are, and afterwards the real model's
outline is laid back over the painting and the model is photographed wearing it. A fault found on the flat sheet
costs nothing; one found after five paintings costs five paintings.

The reference page is [paint](references/paint.md): what the build owes this skill, the texture key, each kind of
model's branch, what each stop means, and the numbers. Read it whole before step 1.

## Takes (from the calling skill)
- The model, built and unwrapped by script: its `.blend` and its plain saved file (`<plain.glb>`, any exporter's).
  What the build must already have done is the first section of [paint](references/paint.md).
- The concept picture the paint must match.
- The texture key: which flat colour stands for which material, and the colour to paint it in.
- The sheets: which pieces share one painting (`--only` names them), and which pieces are close-up parts.
- The asset's own paint folder in the project, written `<paint>` below. Never this skill's folder.

## Gives back
- `<paint>/record.json`: the two answers and every picture call, in order.
- `<paint>/passes/<sheet>-passN.png`: each painting as it came back, untouched.
- `<paint>/<sheet>-history.png`: the guide, the painting and the photographs in one row per pass. This is the
  picture the user is shown.
- When the surface answer is `full`: the normal, roughness and (where the key says) metal maps.
- The calling skill then exports the painted file and runs step 12 on it.

## Rules that always hold
- **Every model's paint goes through its UV map, whatever the kind** [prose]. Character, building, prop, held item,
  foliage, creature: no exception.
- **The pattern is fixed before paint** [enforced by `uv_guide.py` and `uv_health.py`: they stop before any picture
  is written]. A ring that wraps as an oval is squashed UVs: fix the unwrap, never bend the painting to it.
- **One picture call per sheet, recorded** [enforced by `paint_record.py`: it refuses a second full pass without
  `--why`]. A second call on a sheet is a focused edit of the miss, never a fresh repaint, unless its reason is
  written.
- **The first painting is never touched** [enforced by `paint_record.py`: every call's result is filed as its own
  pass]. Every later step reads the filed pass.
- **The picture call sees only its pictures** [prose]. Make it from a folder holding only the pictures sent: the
  template, the edge guide, the concept.
- **One Blender job at a time** [prose]. Each Blender step is heavy; never run two side by side.
- **Say only what a record shows** [prose]. Each report line comes from a tool's last line or a picture you read.

## Before you start
- **Python 3** with numpy, Pillow and SciPy. Check: `python <skill>/scripts/uv_health.py` prints its usage.
- **Blender**, 4.5 or newer, written `<blender>` below.
- **An image model that edits from attached pictures**, for the picture calls (we use ChatGPT image generation).
- `<skill>` is this skill's folder. Every tool is in `<skill>/scripts/`.
- **The calling skill's branch.** A kind of model may add to a step (a character's close-up sheets, a tree's tiled
  bark); the calling skill's own paint step says what.

## Steps
Copy this checklist and tick it as you go. A step closes on its tool's last line. READ means look at the picture
yourself.

1. **Ask the two questions**, before any picture call. The surface: base colour only, or bumps and finish too. The
   edges: match the reference, worn, or none. The answers ride through every revision.
   ```
   python <skill>/scripts/paint_record.py brief <paint>/record.json --surface base|full --edges match|worn|none --said "<the user's words>"
   ```
   Add `--by delegated` when the user left the choice to you, and say what you chose and from what in the reference.
   Check: `paint_record: PASS`. No later call is recorded without it.

2. **Measure the edge wear in the reference.** On the concept, how wide is the worn rim against the part it sits on?
   A rim 6 px wide on a plank 300 px wide is 0.02.
   Check: the fraction is written in the brief. It is `--edge-frac` in step 3.

3. **Draw the template.** The pattern is checked first, and a fault stops it before any picture is written.
   ```
   <blender> --background --factory-startup --python <skill>/scripts/uv_guide.py -- <file.blend> <paint>/<sheet>.png --only <pieces> --size 1024 --by-material <texture key> --edge-mode <the edge answer> --edge-frac <step 2's number> [--cards <pieces>] [--tiled <pieces>]
   ```
   Check: `uv_guide: PASS`. READ `<sheet>.png` and `<sheet>-edges.png`. It also writes `<sheet>-prompt.txt` (the
   request), the legend and `<sheet>-guide.json` (each piece's triangle count and band width).

4. **The ring test, on the model.** A sheet of rings is put on the model. A ring that wraps as an oval or grows
   corners is squashed UVs there.
   ```
   python <skill>/scripts/uv_health.py check <plain.glb> --only <pieces> --size 1024 --rings <paint>/rings.png --heat <paint>/heat.png --json <paint>/<sheet>-uv.json
   <blender> --background --factory-startup --python <skill>/scripts/paint_look.py -- <plain.glb> <paint>/look/rings --atlas <paint>/rings.png --only <pieces> --closeup <close-up pieces>
   ```
   Check: both PASS. READ front.png, back.png and each close-up: every ring round. Fix the UNWRAP, never the
   painting. Keep `<paint>/look/rings/look.json`: every later photograph uses it.

5. **One picture call per sheet.** Send, in this order: the template, the edge guide (none when the edge answer was
   `none`), the concept. The words are `<sheet>-prompt.txt`. Then record it.
   ```
   python <skill>/scripts/paint_record.py add <paint>/record.json --sheet <sheet> --model <picture model> --prompt <paint>/<sheet>-prompt.txt --image <paint>/<sheet>.png --image <paint>/<sheet>-edges.png --image <concept.png> --result <what came back.png> [--shipped 512x512]
   ```
   Check: `paint_record: PASS`. The result is filed UNTOUCHED as `<paint>/passes/<sheet>-pass1.png`; every later
   step reads that file.

6. **Grade the colours** on the flat sheet.
   ```
   python <skill>/scripts/texture_check.py <paint>/<sheet>.png <paint>/passes/<sheet>-pass1.png <texture key> --out <paint>/<sheet>-check.png
   ```
   Check: `0 FAIL`.

7. **Lay the real mesh's wire over the untouched painting.** The wire is read back from the saved file, not from
   the template.
   ```
   python <skill>/scripts/uv_health.py cover <plain.glb> <paint>/passes/<sheet>-pass1.png --template <paint>/<sheet>.png --only <pieces> --size 1024 --wire <paint>/<sheet>-wire.png
   ```
   Check: `uv_health: PASS` (no island left unpainted). READ the wire picture: the numbers find a missed island,
   only eyes find a seam whose two sides disagree.

8. **Photograph the model wearing it**: front, back and each close-up, from the saved camera and light.
   ```
   <blender> --background --factory-startup --python <skill>/scripts/paint_look.py -- <plain.glb> <paint>/look/pass1 --atlas <paint>/passes/<sheet>-pass1.png --only <pieces> --look <paint>/look/rings/look.json --closeup <close-up pieces>
   ```
   Check: `paint_look: PASS`. READ them: a round motif with corners is stretch; a pattern that jumps at a seam is a
   seam fault.

9. **Fix only the miss.** A second call on a sheet is a focused edit of the fault: the first pass attached, the
   request naming the island and what is wrong. Record it with the same `add` and `--focused`. A full repaint needs
   its reason: `--why "<reason>"`. Then steps 6 to 8 again on the new pass.
   Check: `paint_record: PASS`; pass 1 is still there, untouched.

10. **Side by side, one scale.** The guide, the painting and the photographs in one row. Each revision adds a row
    under it, taken from the same camera and light.
    ```
    python <skill>/scripts/paint_sheet.py <paint>/<sheet>-history.png --guide <paint>/<sheet>.png --painted <paint>/passes/<sheet>-passN.png --render <paint>/look/passN/front.png --render <paint>/look/passN/back.png --label "pass N: <what changed>"
    ```
    Check: `paint_sheet: PASS`. Show the user this picture.

11. **Bumps and finish, only when the surface answer is `full`.** One more picture call: a relief of the painted
    sheet, recorded with `add` under its own sheet name. Then the maps, then their effect MEASURED on the model
    under a moving lamp.
    ```
    python <skill>/scripts/relief_maps.py prompt <paint> <sheet> <painted.png>
    python <skill>/scripts/relief_maps.py maps <painted.png> <relief.png> <paint>/<sheet> --template <paint>/<sheet>.png --key <texture key>
    <blender> --background --factory-startup --python <skill>/scripts/paint_look.py -- <plain.glb> <paint>/look/maps --atlas <painted.png> --normal <paint>/<sheet>-normal.png --roughness <paint>/<sheet>-roughness.png [--metal <paint>/<sheet>-metalness.png] --only <pieces> --look <paint>/look/rings/look.json --sweep 8
    ```
    Check: `relief_maps: PASS`, then `paint_look: PASS` (the maps change the light on the model by at least 0.004; a
    flat map is refused). READ the sweep frames. A metal map is written only where the key marks a slot
    `"metal": 1`.

12. **Reopen the saved, painted file** (the calling skill's export). Is it still the mesh that was painted, and are
    the pictures really attached?
    ```
    python <skill>/scripts/uv_health.py check <painted.glb> --only <pieces> --size 1024 --template <paint>/<sheet>.png --counts <paint>/<sheet>-guide.json
    python <skill>/scripts/uv_health.py bound <painted.glb> --only <pieces> --expect color
    ```
    Add `,normal,rough,metal` to `--expect` for what step 11 made.
    Check: both `uv_health: PASS`.

Putting the painting on the model for the export is the build script's job: one material per sheet, its base colour
the painting. `paint_look.py` puts a picture on only to photograph it and never saves the file.

If a step fails, the tool's last line names the fault. [paint](references/paint.md), The stops, says what happened
and what to do: the unwrap for a pattern fault, a focused edit (step 9) for a paint fault.

## Done means
- `paint_record: PASS` for the brief and for every call; `uv_guide: PASS`; `uv_health: PASS` on check, cover and
  bound; texture_check `0 FAIL`; `paint_look: PASS`.
- The wire picture and every photograph read by eye: every ring round, no seam whose sides disagree.
- `<sheet>-history.png` shown to the user, one row per pass.

Report to the calling skill:
```
uv-paint ...... <asset>, <n> sheet(s), surface <base | full>, edges <match | worn | none>
   pattern ...... uv_guide <PASS | the stop's line> ; rings <round | where not>
   calls ........ <n> recorded (<n> focused) ; passes kept <n>
   grades ....... texture_check <0 FAIL | n FAIL> ; cover <PASS | islands missed>
   on the model . paint_look <PASS | fault> ; maps <measured x | not asked for>
   saved file ... check <PASS | NOT RUN> ; bound <PASS | NOT RUN>
Not checked: <each step skipped, and why>
```

## Gotchas
- **A painting can pass its colour grades and still sit wrong on the model.** The grade reads the flat sheet only.
  That is why step 7 lays the saved mesh's wire over the painting and step 8 photographs the model wearing it.
- **A twin can hide a close-up.** When a copy stands between the camera and the piece, `paint_look.py` cuts away
  whatever stands in front of a close-up's piece, and keeps its neighbours.
- **A bevel left as a modifier is fine; a bevel added later is not.** Blender gives a bevel modifier's faces usable
  UVs, so the template draws the mesh as it will be saved. A bevel added AFTER the template is a different mesh,
  and step 12 refuses it.
- **Blender and the saved file split their faces differently.** So "has the mesh changed" compares triangle counts,
  UV area and UV box across the two, never a raw fingerprint.
- **An image model copies what it sees.** Dark border lines come back as painted cracks, and red guide marks come
  back as red streaks. So the edge guide has no border lines and marks inward folds navy.

## Example
An illustration of the order: a wooden crate, one sheet.

The user answers "base colour only" and "match the reference". The worn rim in the concept is 6 px on a plank 300 px
wide, so `--edge-frac 0.02`. Then, in order:
```
python <skill>/scripts/paint_record.py brief <paint>/record.json --surface base --edges match --said "base colour only, match the reference"
<blender> --background --factory-startup --python <skill>/scripts/uv_guide.py -- crate.blend <paint>/crate.png --only Crate --size 1024 --by-material <texture key> --edge-mode match --edge-frac 0.02
python <skill>/scripts/uv_health.py check crate.glb --only Crate --size 1024 --rings <paint>/rings.png --heat <paint>/heat.png --json <paint>/crate-uv.json
```
The rings read round, so one picture call is made and recorded (step 5), graded (6), wired (7), photographed (8) and
laid out for the user (10). Step 11 is skipped: the surface answer was `base`. The report's last line:
`Not checked: step 11 (not asked for); step 12 (the export has not run yet)`.

## Limits and hand-offs
- The model's build and unwrap: the calling skill. So is putting the painting on the model for its export.
- Step 2 is a measurement by eye and ruler.
- Sizes are in studs, Roblox's unit: one stud is one unit of the model's file. For another engine, read "stud" as
  your own unit.
- In Roblox, bump and finish pictures go on by hand, in a SurfaceAppearance.
- Treat a number as a pointer and let the user's eye decide.
