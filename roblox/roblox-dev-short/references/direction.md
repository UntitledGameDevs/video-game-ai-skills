# Direct the Short

Read this when writing the commands (step 2), blocking the film (step 6) or adding effects (step 7).

## Find the last image before writing the first prompt

Picture one legible payoff in the vertical frame. Reduce it to a dark silhouette at phone size. Pick the small action that will make the payoff feel earned. For a sky railway, the early hook is a boot stepping onto a track that has only just appeared. At the end, that same track folds into wings. A gag or reversal should make the next prompt feel necessary.

Use [sky-rail.json](sky-rail.json) as a working format. Replace every line and result with concept-specific choices. Keep the player's voice casual. Use short verbs, names the viewer can track, and one readable consequence per line. A two-part prompt can set up a reveal and its immediate counter. Type the full idea before its result. Let the previous command keep playing underneath the next line. Make each command understandable on mute. Use the user's preferred spelling and censorship on screen and in captions.

## The 40-second cut

These are editable defaults from the production. Indices start at zero. The action column marks the first result frame and the first frame without that prompt.

| Type | Action | What the audience should see |
|---:|---:|---|
| 35 | 168 | Start behind an ordinary moving avatar. Give a two-second promise with a cutout of the goal, then change the avatar or tool in stride. |
| 268 | 390 | Build the place under the player. The next steps prove it can carry weight. |
| 459 | 592 | Change the weather or the rules of the world. Carry the effect onto the character and ground. |
| 662 | 795 | Introduce the main obstacle or discovery. Take time to show its scale in the same camera. |
| 1020 | 1145 | Test the new ability. Let the player react to its force. |
| 1172 | 1310 | Set up the reversal. Finish braking during the command. A rescue, mistake or pressure change interrupts the plan. |
| 1370 | 1480 | Pay off the complication. Leave a small visual or sound beat near 1540 so the gag lands. |
| 1555 | 1692 | Demand a solution that transforms something already in the scene. Give this last command the longest read. |

Use fewer prompts if the idea is simple. A builder can finish an impossible house, a racer can beat a storm, a gardener can grow a city. Give the obstacle and solution different silhouettes. Only the last section needs the biggest camera move.

For the reference rhythm, reveal the upgrade at 1736. Land and compress at 1806. Keep gathering force through 1892 and 1953 with two distinct shifts of weight. Release at 2028. Make the exact contact or breakthrough readable at 2074 before an effect overtakes it about five frames later. Recoil, then find the iconic pose around 2130. Hold its shape with breathing, hair, fabric or engine movement. Open the invitation over that same shot from 2220 through 2399. End while the subject is still moving. Preserve the center of the shot for the payoff.

When changing duration, retime the prompt boundaries, action keys, beats, outro, camera, audio and VFX together. A 30-second film has 1,800 frames and 60 half-second samples. A 40-second film has 2,400 frames and 80 samples. Count the outro inside the total unless the brief says otherwise.

## Animate like a game

- Build a real 3D level and a follow camera. Start just behind the avatar, with headroom, shoulders and feet visible above the panel (it sits at y 1186 to 1460 of 1920, inside the phone's safe box; the app's own title and buttons cover everything below y 1500 and right of x 930). Keep the horizon readable. Let the camera follow translation with mild lag and absorb most head bob. Use the grid, contact shadows and near rocks to prove forward travel. Introduce near, middle and distant shapes with clear scale differences. Keep distant landmarks large enough to frame the payoff. Check the camera path for occlusion.
- Work out the stopping point before building the ground. The original walk progressed about 4.76 studs per second after the run. At that speed a 36-frame eased stop still needs 1.43 studs. Leave the full approach plus overscan. Preserve the fixed world and camera path across a character change. Carry the pose, heading and contact foot onto the upgraded rig.
- Animate weight transfer first. Keep the sole planted in world space during stance, swing the free foot on an arc and solve the hips and knees to reach it. Measure each model's real lowest shoe vertices. Counterrotate pelvis and shoulders, swing opposite arms and ease into a braced stance during typing. Pin to a moving surface in that surface's space. Check sole drift, heel clearance and contact shadows on the evaluated meshes.
- Drive cape edges, coat panels and straps from pinned roots. Mix wind with the character's acceleration. A shock front reaches the nearest edge first, blows the rest back, then releases to a damped flutter. Avoid locked parallel movement. Give a large creature a continuous traveling body wave, delayed tail motion and an independently aimed head. Fade procedural offsets around exact contact keys.
- When the environment changes material, subdivide the contact area and animate the mesh. Sample that same field for soles, shadows and loose objects. Compress where weight lands, propagate delay by distance, rebound into launch and ring down. Keep far geometry rigid. Check the transition in profile.
- For each major action, block anticipation, trajectory, exact contact, a brief hold and recoil. Project the two contacting points through the active camera and verify their 3D distance too. Keep the camera on the readable side of the action. Inspect at speed, at quarter speed, and frame by frame across contact. Separate arms and legs from the torso in the final silhouette. Keep a clear gap around the pose on all sides.

## Optional math for a Blender builder

Import `scripts/motion.py` by adding the skill's scripts directory to the Blender build script's Python path. It uses studs, Z up, positive Y forward and 60 fps. Set Blender's first frame to zero or offset once at the boundary. Key the actual rig and evaluate its result. The helper supplies targets only.

```python
import motion
travel = lambda frame: motion.road(frame, 4.76 / 60, brake=1188, stop=1224)
impulses = [(1806, 0, 0, 0.6, 3.5)]
floor_z = lambda x, y, t: motion.surface(x, y, t, impulses)
left, load = motion.foot(t, -1, travel, ground=floor_z)
right, other_load = motion.foot(t, 1, travel, ground=floor_z)
```

Adjust stride for the leg reach. Blend into a custom stop pose, especially for staggered feet. Use `pin_error` on evaluated sole and ground point pairs during each stance. Look for sliding above about 0.02 stud or visible penetration and retest after retiming. Use `wave` on the creature's local normal and up axes, with arc-length spacing and fixed head control.

## Make the effects explain the motion

First watch a clean playblast. Then build an effect list with trigger frame, attachment, travel, duration, depth, light response and sound. Track each socket from the evaluated mesh and camera every frame. Save object masks or depth where the foreground crosses the effect.

1. Carry ambient layers behind the cast, with parallax, drifting clouds and spatially separated silhouettes.
2. Show buildup on the body and nearby surfaces. Let weather light the world. Use one coherent palette per effect.
3. At contact, show the physical hit before the white core, directional pressure wave, fragments, rim light and restrained camera impulse. Give the different layers different lifetimes. Keep the striking outline legible.
4. Let sparks, debris and trailing smoke inherit direction and depth. Occlude behind the cast, light nearby surfaces and taper away. Reserve the brightest contrast for the payoff. Check the result at phone brightness and remove any layer that hides the action.

Render a clean plate and a separate composite. Use the real 3D motion as the film. The half-second board is for spotting timing and composition issues. Preserve the editable source so an isolated review note does not require rebuilding the whole movie.
