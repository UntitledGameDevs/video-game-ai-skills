# Pictures on meshes

Read this when making, choosing or placing any picture. A picture gives a shape its surface; the depth always comes from the mesh.

## Making them
- One picture per job (cloud, flame, crystal, light, water), HD, in the effect's own palette, with large and small detail together.
- Smooth, painted detail. No hair-thin fibres on thin or fast shapes: they read as scratches.
- All the frames of one animation are painted together, in one style: a new drawing for every frame, never sets stitched together, never
  blended in-betweens.
- One colour family a picture. Tones packed side by side bleed into each other and leave specks and lines on small shapes.
- Never the concept painting itself, and never someone else's picture without the right to use it. A bought pack's pictures stay out of a game until the person
  says so. Note where each came from.

## Before one goes on
- Look at the colour and the see-through part apart. View it on black AND on mid grey.
- Know what each channel holds, which way is up, the order of rows and columns, and whether it is colour or plain data (a mask is data).
- A sheet of frames: open the real cells, the small accents too. A 2 by 2 sheet read as one cell draws four bursts.
- Padding between cells, and a look at the small far-away version: a neighbour must not bleed in.

## Playing a sheet of frames on a mesh
- The frame comes from the shape's own age: `floor(age x frames a second)`. A loop wraps round; a one-shot stops on its last frame.
- Hidden before its start and after its last frame. A one-shot that stops needs an EMPTY last cell or an explicit end.
- The frame's clock never depends on how fast the film was recorded.
- Stay half a pixel inside each cell so the next one cannot show.
- The mesh changes shape as well. A moving picture on a still mesh is a screen, not an effect.

## Sharp and true on the shape
- For every big piece, work out picture dots per screen dot. Under 1 it goes soft, like wax. Lay the picture on from the
  side the lens sees and spend nine tenths of it there.
- Multiply out a book of pictures before painting it: width x height x 4 bytes x frames.
- Open every painting full size before it goes on a mesh. A seam or a thin outline is plain there and hard to trace later
  in the film.
- A texture that looks streaky: first check how the mesh wears it (sideways drag and stretch), then the painting. A good
  picture dragged across a ring turns into stripes.
- Pull the painting along a stretched flame; never stretch the painting over it.
- Balls, hands, fingertips: cut the noise out of a solid block (3D). Noise painted on the flat picture gathers in a star
  at the poles.
- A mark painted for one pose of a moving shape (burnt tips, a rim) is wrong in every other pose: put it in the shape or
  leave it out.
- A small picture with a bright top and a dark bottom bleeds round its edge as white dots.
- When a piece is rebuilt for its shape, lay its painting beside the old one at the same size before filming. A better
  shape in a softer picture is a loss.

## After the build
- Read back which picture each finished mesh wears, and compare with the list.
- A spark that shows as several copies in rows means its sheet is being cut wrongly: check the cell and the cut first.
