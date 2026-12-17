# The paint reference: what the build owes it, the texture key, each kind's branch, the stops, the numbers

Read this when you run `uv-paint`, whole, before its step 1. Its `SKILL.md` holds the twelve steps, the gotchas and
the limits. `<skill>` is the uv-paint skill's folder, where the tools live.

Contents: what the build must already have done · the texture key · each kind's branch · the stops and what each
means · which maps ship · the numbers.

## What the build must already have done

The pattern is cut from the finished shape, so these come first, in the build script:
- **Edges before the pattern.** Bevel every visible edge in the build script, THEN unwrap. A bevel left as a modifier
  is drawn as it will be saved (its new faces counted). A bevel added after the template is drawn is a different
  mesh, and step 12 refuses it.
- **Every visible piece its own place on its sheet.** Two different pieces on one place get one painting between
  them. Three kinds of sharing are allowed, each written down by the tools, never silent: true copies at one size
  (five identical windows: the same UVs), see-through cards (`--cards`: leaves, grass, flowers, where every card
  reuses one sprite), and tiled pieces (`--tiled`: one seamless picture repeated, a trunk's bark or a long wall's
  brick).
- **Side faces upright.** Up on the model is up on the sheet, so grain and ridges land the right way. An image model
  paints "vertical" as up the picture.
- **Materials named by slot.** Each Blender material is named `slot_<name>` or `<name>`, matching a slot in the
  texture key.
- **Ends that must not be missed.** Put the vertices of any end, tip or small face that has to be painted (a beam's
  end grain, a finger tip, a sword's point) in the vertex group `paint_priority`. The edge guide marks them teal.
- **Close-up parts get their own sheet** (a face, a held item's grip, a sign): a bigger painting for the part the
  camera comes close to, instead of a few pixels of a shared one.

## The texture key

A texture key is your project's own file: a paint-by-number legend. Each slot is one material. It has a flat KEY
colour for the template, the words that tell the painter what it is, and one or more colour columns to paint it in:

```
{"style": "<how this project's textures look, in a sentence or two>",
 "column": "<the colour column to use when none is asked for>",
 "slots": {"plank": {"key": "#F58231", "paint": "sawn wooden planks", "meadow": "#CD6927", "snow": "#B9A28A",
                     "rough": 0.78, "metal": 0},
           "iron":  {"key": "#4363D8", "paint": "dark forged iron", "meadow": "#4A4F58", "rough": 0.45, "metal": 1}}}
```

- `style` and `column` are optional. With one colour column, no option is needed.
- A column is a variant of the same asset: a biome, a season, a team colour. `--column <name>` picks one.
- `rough` and `metal` are read in step 11. A slot marked `"skip_check": true` (a glow set in the engine) is not
  graded.
- Key colours must stand apart: from each other, from the unused grey, from the border lines, and from pure white
  and black. `uv_guide.py` refuses a template where two that meet are too alike.

## Each kind's branch

The steps are the same for every kind of model. What a kind adds:
- **Building.** One sheet per material family. True copies (windows, posts) share. A long wall or roof whose brick
  or shingle is one repeated picture is named with `--tiled`.
- **Character.** Garments are their own pieces with thickness. Sheets for the body, the garments and the hair. The
  head and the hands are close-up sheets. Every rig is painted from the same two answers.
- **Prop and held item.** One sheet for the whole prop where it fits. The grip and any label are close-up parts. End
  caps and tips go in `paint_priority`.
- **A tree.** Its paint is its pictures (a bark tile, a leaf sheet), so there is no picture call:
  `python <skill>/scripts/uv_health.py check <tree.glb> --tiled <Trunk> --cards <Leaves> --json <paint>/uv.json`
  (the bark's repeats and pixels per stud written down, squashing still a FAIL; the cards' reuse written down),
  `python <skill>/scripts/uv_health.py bound <tree.glb>` (both pictures really attached), then `paint_look.py --
  <tree.glb> <paint>/look --closeup <Trunk>` with no `--atlas` (the saved file's own pictures). A rock, a stump or
  an atlas painted by a picture call runs steps 1 to 12 whole.

## The stops, and what each one means

| The tool says | What happened | Do this |
|---|---|---|
| `piece(s) with no UV map` | a piece was never unwrapped | unwrap it in the build script |
| `face(s) mapped outside the 0-1 square` | an island hangs off the sheet, or the piece is tiled and was not named | move it inside, or name the piece with `--tiled` |
| `face(s) with zero size on the sheet` | a face has real size on the model and none on the sheet | unwrap it: every visible face needs room |
| `overlap(s) between or inside pieces` | two pieces, or two faces of one, on the same place | re-pack; true copies at one size may share, cards are named with `--cards` |
| `scaled copy sharing a painting` | a copy over 1.25 times bigger or smaller shares its original's painting | give the scaled copy its own UV space |
| `island pair(s) closer than N px` | two islands will bleed into each other | a wider margin, or a bigger sheet |
| `piece(s) squashed on the sheet` | over 10% of a piece is mapped more than twice as long one way as the other | unwrap it again (cut a seam; unwrap a curve as a strip) |
| `fault(s) on tiled pieces` | a tiled piece's picture is squashed, or a face has no room | unwrap it so the tile keeps its shape |
| `material(s) match no slot` | a material's name is not a slot in the key | rename the material `slot_<name>` |
| `key colour clash(es) on this template` | two key colours that meet are too alike | a new key colour, then draw every template that used the old one again |
| `tilted side face(s)` | up on the model is not up on the sheet | rotate the islands upright, or `--allow-tilted <Name>` when it is tilted on purpose |
| `the template does not lie on this mesh` | the saved file is not the mesh the template was drawn from | draw the template again from this file, then paint |
| `piece(s) changed since the earlier check` | the mesh changed after its template (a bevel, a modifier, a re-pack) | the same: template again, then paint |
| `island(s) with no paint` | the painter left a piece in the template's flat colour | a focused edit of that island (step 9) |
| `piece(s) with no color picture attached` | the export carries no picture on that piece | fix the build script's material, export again |
| `the bump and finish maps do nothing on the model` | the maps are too weak to see under a moving lamp | a stronger relief or a larger `--depth`, then measure again |
| `no brief yet` | a picture call before the two questions | ask them (step 1) |
| `already has a pass` | a second full repaint with no reason | a focused edit, or `--why` |

Warned, never failed: islands under 36 px (too small to hold a brush stroke: give the piece room, or its own sheet),
pixels per stud more than twice off the sheet's middle, mild squashing (over 1.5).

## Which maps ship

The painting always ships. Bumps, roughness and metal each cost another picture in a phone's memory: which of them
ship is your project's budget. Paint a close-up sheet large and ship it at the budget's size;
`paint_record.py add --shipped WxH` writes both sizes down.

## The numbers

Starting values. Change them for your assets; they live at the top of `uv_health.py` and `paint_look.py`.

- Squash: fail over 2.0 on more than 10% of a piece, warn over 1.5.
- A copy sharing a painting: within 1.25 times the size.
- Margin between islands: 4 px at 1024, 2 px at 512 (`--pad`).
- An island is unpainted at half its pixels.
- The template may miss 0.5% of the mesh.
- The maps must change the light by 0.004 of black to white.
