# The Roblox port

Read this when the effect is for Roblox, before its first mesh. Sources: **O** = our own tests in Studio; **M** = measured in Studio by another effects
maker. Test an M number once before leaning on it.

## Meshes and drawings
- **Every layer stays a layer.** Never one flipbook of the whole effect. A 3D mass becomes one mesh per frame, each frame cloned once and
  toggled (swapping a part's mesh per frame costs milliseconds), or a shape built at play time from parts.
- **Self-lit:** colour and shading are baked into the mesh's texture from one light; the part is lit by its own emission so the world's
  light does not shade it twice. Pick the brightness from the concept and stay under the bloom threshold, or set bloom on purpose.
- An imported mesh turns half a turn about the up axis: place it with a half-turn after its frame.
- At most 20,000 triangles a mesh. Keep a picture to 1024 a side (Roblox accepts up to 4096; a picture made in code, 1024 at most); about one picture pixel per screen pixel at the closest camera.
- See-through things sort by their part's middle: overlapping soft layers may swap as the camera moves.
- Size by what shows on film, not by the bounding box (shapes fill a third to a half of it); size width and height apart, and measure the
  box against the camera so a close shot does not sit inside a wall.
- A guard that skips pieces near the camera can skip the hero moment: check it on the film.
- Studio draws about 15 frames a second while recording: record slowed and speed it back up. A still capture proves nothing about motion.
- Upload only after looking at every page that goes up; warm every piece before its first showing; keep each upload's receipt.
- A sprite in someone's source effect does not become a flat card here: give it a small closed mesh.
- Make all the copies ahead of time, unseen, during loading: making them when the move starts causes a hitch.

## From big moves (O)
- A tint on a glowing piece is multiplied onto its own colour, never set over it: the engine keeps part of the brightness
  in that colour, and white over it burns out.
- In a daylight start, near-black dots in a film's first frame mean an odd Studio opening: film again.
- One script holds 199,999 letters. Long lists of numbers made by a tool go in a script of their own.
- Pack from a saved copy, never from a folder somebody is still editing.

## Soft edges
- A see-through picture on a part with `Transparency` exactly 0 is cut to a hard or dotted edge. At **0.02** it blends smoothly. (O and M)
- Solid shapes stay at 0.
- Give every soft shape real depth. Softness is never a reason for a flat sheet.

## A surface that makes its own light (M)
No single switch makes a textured mesh ignore the world's light. These settings together do:
- a black `MeshPart` with a `SurfaceAppearance`, `AlphaMode` Transparency;
- the picture as its colour map; plain white as its emissive, metalness and roughness maps;
- `EmissiveStrength` at 256 (the value these numbers were measured at; Studio's slider stops lower, a script may set more), then dimmed through `Color`: all three channels at the square root of (wanted light / 256). For
  a wanted light of 2.56 that is 0.1.
Black, metallic and fully rough together leave the surface nothing to reflect, so outside light has no effect on it. Check it by changing the time of day: the effect must look
the same.

## Light and glow (M)
- Roblox mixes see-through layers rather than adding their light. Many bright layers on top of each other come out darker than in an engine
  that adds: use one brighter core instead of more layers.
- Leaving bloom out of a place does not remove it: light above 2 glows anyway, until a `BloomEffect` with `Intensity` 0 is added. To
  compare films, turn it off; in the game, set it on purpose.
- `Lighting.ExposureCompensation` changes every effect: set the place's light first, then judge.
- Colours seen in another engine or a painting are matched on a Studio film, never by copying the number.
- A dark lit piece loses its painting. Tinted very dark, stone under a lamp shows only the lamp's shine, one flat colour, however good
  and sharp the picture is. Give lit stone, bark and metal a relief map (a normal map made from its own painting), and make the scene
  dark with the light, not with the tint. (O)
- White scratches in smoke or dust are shine, not paint: a face standing steeply to the lens glints under a lamp behind it, whatever
  its colour. A darker colour and a metal map do not cure it. Give the soft mass its own normals, a soft dome toward the side that
  turns to the lens (normal = unit(x*0.6, y*0.6, 1)); the shape stays as it is. Try this before turning a lamp down. (O)

## What Roblox does to an effect
- See-through parts are ordered by their middles, not by pixel. If two soft layers swap, merge them or make the inner one solid.
- The floor cuts whatever goes below it, with no softening: lift the shape or shape its foot.
- A mesh draws from one side unless `DoubleSided` is on. Close the shape first; do not hide an open one that way.
- A shape made to face one camera thins out from the side. None are allowed here.
- First person may sit inside the effect: games with that view need it tested.
- Bending the scene behind it, fading at depth and light that follows the eye do not exist: say so when a reference uses them.

## Cost
Time it on the slowest phone or PC the game supports. Pictures take most of the memory (a 1024 page is about 5 MB fresh, 1.4 MB once packed: M);
triangles in view and see-through layers over each other take the frame time. If it must be lighter, in the order it shows least: leave out far
small pieces, smaller pictures on big soft shapes, a second lighter copy for weak devices, and only then fewer drawings. Say which was done.

## Playing it in a game
- The server says that it happens, where and when; each player's own screen draws it.
- The effect never stands in the path of the rules: the result (damage, a win, a door that opens) is applied before the effect is called,
  and the call is guarded (`pcall`, or its own thread). An error inside an effect once made a boss unbeatable.
- Build one copy, warm it while the map loads, keep it, play it again. A few copies for casts that overlap.
- Needed controls: place, play, stop, clean up, speed, follow a moving part, and, where the effect is held, its three parts (begin, keep going, finish).
- It plays from the effect's clock, so a hit-stop can pause it. A recorded take plays the same way every time and does not react to the map:
  build the beam's end or the bounce as its own event.
- A preview read from files on your own computer works only in Edit on that computer. A game needs the pictures and meshes uploaded.

## Uploading
Emitters, beams and trails show only uploaded pictures: a picture made in code renders plain on them, with no error, and an asset id from
a pack, the Toolbox or another account can fail to load in your game. So an effect's pictures are uploads, and uploads stay on the account
for good. Uploading meshes and pictures is the person's own step, on their own account. Ask the account's owner, for each effect, and upload only on
their yes. Look at every picture first. One refusal ends the batch: nothing more goes up until the owner knows. Keep each
receipt so nothing goes up twice.
