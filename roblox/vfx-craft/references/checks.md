# Measured checks

Read this when an effect is filmed or its shapes are baked, before calling it done, and when judging someone else's effect.

Each line is a check with its number and what a fail looks like. A check is run on the filmed effect or on the baked shapes, never on a
description of them. A check that passes every case proves nothing: break one layer on purpose once and watch the number move.
A check that counted nothing says unknown, never passed: print how many things it looked at.

| Check | Measure | Pass | A fail looks like |
|---|---|---|---|
| Nothing frozen | exact repeated frames and the share of changed pixels in the effect's area, per frame | no exact repeats inside a moving stretch | a puff that slides as one still picture; a loop that stops |
| Nothing static (by eye) | 8 frames in a row of each key moment, cut and looked at | every mass and accent a new shape in each | a spark that only moves or spins; a still shape sliding |
| Grey pilot read | the grey shapes from front, side, behind, above, floor level, at several moments | every mass has depth from every side; gaps open; no twin shapes | a paper-thin sheet edge-on; a ring of identical lumps |
| Closed shapes | the shape's signed volume (sum over faces of v0 · (v1 x v2)) | positive for every closed mass | negative: the shape is inside out and draws from the wrong side |
| No flat cards | every layer listed with what it is built from | each one a mesh with thickness from every side; only a full-screen frame, words or a faint far background may be flat | a sheet that turns to the camera; a particle picture as a cloud |
| Picture sharpness | a picture's pixels per frame against its size on screen at the closest shot | at least 1 to 1 | a blurry cloud; a 256-pixel frame stretched over half the screen |
| Picture edges | how much of a see-through picture's border is not fully clear | near zero (a project's recipe checker holds the number, where it has one) | a visible square; a hard cut line round a soft shape |
| Right picture on | each finished mesh's picture, read back after the build | the one meant for its job | one picture on everything; a mesh left plain |
| All the way round | a circle film in colour, plus front, side, back and above | full from every side | a shape that thins to a line; a rim painted on one side |
| Size | the effect's size on film against the target's size on film | matches the concept at the same second | sized by its box: a third to a half of the intended size |
| Light | how long a light flash lasts | 1 to 3 frames at 60 a second, local | a glow that holds; the whole scene lit by a spark |
| Releases | the last frame of every one-shot sequence | empty | a shape frozen on screen after its moment |
| Fades | the fade times of a mass's lumps | each lump its own time, outer ones first | the whole puff shrinking on one clock like a balloon going down |
| Against the concept | the concept and the film at the same second, side by side and overlaid once per view | path, peak, contact, empty spaces and colour regions match | a different ground plan; the hole where the concept has mass |
| Dark against bright | the dark mass and the highlights at the key pose, on a bright AND a dark ground | both still read | detail washed white by an additive layer |
| Cost | frame time on the real target device with the effect playing | within the device's budget | measured only on the build machine |
