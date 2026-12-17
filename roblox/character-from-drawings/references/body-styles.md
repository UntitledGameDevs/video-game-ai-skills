# Body styles: the shape of any Roblox character's body

Every Roblox character is built from the same blocks on the same joints. What makes a knight, a kid, a robot, a
bodybuilder or a plush mascot look different is two things. The skill sets both with numbers and a picture, never
with words alone. Words like "a tiny bit less blocky" were once read by a builder as "barely change it".

1. **The frame:** how tall, wide, deep and big-headed the body is. Roblox's own body scales, never invented sizes.
2. **The style of each body region:** how far each block moves off its box, and what is carved into it. One row of
   the style table below, with its picture as the target.

**The concept is the target, first.** Where the concept shows a body region, that region is built to look like the
concept. Its own crops (front, side, back, and the three-quarter for the eye) are the target pictures, and every
drawn sheet of that region has them attached. The row below is then only the nearest name and the measured bar. A
row's own picture is the target only where the concept does not show the region (covered, cropped, a rough sketch).

Both are written in `brief.md` at step 2, picked from the user's words or the concept, and the user sees them with
the concept art (step 3) while the run goes on. The way of building never changes: whole blocks on Roblox's joints,
nothing cut at a joint, the paint shades what is carved and invents nothing, no round bulbs stuck on a flat face.

## 1. The frame: Roblox's own body scales
Roblox scales an R15 body with six numbers (HumanoidDescription and the experience's avatar settings): height, width,
depth, head, body type (0 classic blocky to 1 more realistic) and proportion (0 normal to 1 slender, only with a body
type above 0). Pick the six from the concept (a stocky dwarf: low height, full width and depth; a slender elf: body
type and proportion up; a kid: low height, big head). Keep them inside the ranges Roblox allows today, looked up
every run in Roblox's own documentation, never from memory: the ranges have changed before. Turn them into studs
with rig-and-moves' `rig_points.py` (Roblox's own rig sizes from `standard-rigs.json`), and write the six and the date you
looked them up in `sizes.json`. R6 has no scales: its classic blocks keep their sizes and take the same style rows.

## 2. The style of each region
Regions: the torso, the arms, the legs. The head keeps Roblox's head shape with its features as a flat print,
unless the concept's head is a custom shape, which is then a piece with its own sheet. Each region takes one row; a
knight may have Hard-surface arms and legs and a Chiselled torso under a cloth tabard. A region covered by clothes
takes the style of the clothes' surface (cloth folds are the forms carved).

### The dials (each block measured in its own width w, so they hold for any size and any frame)

| Dial | What it measures | How |
|---|---|---|
| round | the corner radius of the block's outline, front and side | `scripts/body_style.py` on a drawn view or a render of the built part |
| swell | how far the widest form pushes past the block's narrower end | `scripts/body_style.py` |
| carve | the deepest groove or panel line below the surface beside it | on the mesh, in Blender (step 7) |
| forms | what is carved, named one by one | by eye, against the row's list and the concept |

### The rows

| Row | For | round | swell | carve | Forms carved | Picture |
|---|---|---|---|---|---|---|
| Classic block | the default Roblox look, simple NPCs | at most 0.05 | at most 0.01 | none | none (detail is paint) | `body-styles/A-classic.png` |
| Chiselled | lean or athletic people, a hint of muscle | 0.07 to 0.12 | at most 0.03 | 0.04 to 0.08 | the main lines: 2 or 3 grooves a face, padded between | `body-styles/B-chiselled.png` |
| Carved block | strong characters in the Roblox look | 0.05 to 0.12 at the corners (square ends and joints) | 0.04 to 0.10 a side where the concept's view shows the pads (a front view may stay nearly straight, 0.005 to 0.03, while the side waves) | 0.08 to 0.15 | CARVED AND PADDED: crisp valleys cut into the block, and every main muscle a big full pad built out on top of it, standing proud of the box, filling its face and pushing the block's sides out, so the silhouette waves with the muscles in each view as the concept's same view does. Only the area where the block connects stays flat and straight. 3 to 5 pads a face, each spanning at least a fifth of the face's height, together filling the face edge to edge: shoulder dome, biceps, triceps, the forearm's long muscles; the thigh's front muscles, kneecap, both calf heads. Never small lumps crammed in one corner, never a flat face with grooves | `body-styles/C-carved-block.png` (see the note below) |
| Rounded muscular | chunky fighters whose concept rounds the block's outline | 0.15 to 0.25 | 0.05 to 0.12 | 0.08 to 0.15 | as Carved block, and the masses push the outline out | `body-styles/C2-rounded-muscular.png` |
| Heroic | superheroes, bosses, cartoon brutes | over 0.25 | over 0.12 | over 0.15 | full stylised anatomy, tapered wrist and ankle | `body-styles/D-heroic.png` |
| Soft | kids, cute, chubby and plush characters, mascots | over 0.25 | 0.03 to 0.10 | none | none: smooth, puffed | `body-styles/E-soft.png` |
| Hard-surface | robots, armour, mechs | 0.03 to 0.08 (bevels) | at most 0.03 | 0.03 to 0.08 | flat plates, straight panel lines, recessed joint bands | `body-styles/F-hard-surface.png` |

Each row's picture measured with `body_style.py --split 3` on the arm and the leg: Classic round 0.04 to 0.06,
swell 0; Chiselled round 0.07 to 0.08, swell 0.003; Rounded muscular round 0.28 to 0.30, swell 0.12 to 0.13; Heroic
round 0.40 to 0.48, swell 0.24 to 0.44; Soft round 0.18 to 0.22, swell 0.02; Hard-surface round 0.04 to 0.06, swell 0.
A row's numbers change only by remaking its picture and measuring it again.

**Note on the Carved block picture.** The image tool drew it rounder than asked (round 0.16 to 0.23, swell 0.11, the
shoulder dome lifting the outline). It shows how the masses fill a face; the row's numbers and your own concept's
crops are the target for the outline.

### A character no row fits
A creature with fur, scales or a shell, or anything between two rows: write a custom row in `brief.md` (the four
dials as ranges, the forms named from the concept), draw its own target picture first (an arm and a leg the same way
as the rows' pictures, in the concept's material), measure it into the row, and show it with the concept art. It is
then used exactly like a table row.

### Where blocks meet stays flat, in every row
A block's joint ends (where limb meets limb: shoulder, elbow, hip, knee, ankle, neck) and the patch of a side face a
neighbouring block touches at rest (for the upper arm: the shoulder and underarm, the top of its inner side) are flat
and straight-edged. The rest of every face is free and carries the carving and pads. A first try at this rule made
the WHOLE inner face flat; that was wrong. Only the touching patch is. Checked per view with `scripts/contact_edges.py`
and `scripts/body_style.py --contact`.

## Picking
1. The concept shows it: the row nearest the concept's own crops, measured (`body_style.py` on the crops, with the
   plain background around them).
2. Otherwise the nearest row to the concept's limbs by eye, per region, written in `brief.md` with why.
3. The bar is both ways: a part outside its row's range fails, too blocky or too round alike.
4. Never lower a number by flattening pads the concept shows. Each angle's round and swell come from the concept's
   own crop at that same angle; the row's range is only for angles the concept does not show.
