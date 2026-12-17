# Ensemble direction and interaction checks

Read this when the Short has more than one actor, a change of form, or anything touching, carried or handed over (step 4 and step 6).

Derive the cast from the idea. The viewer might control a single avatar, several builders, a vehicle, a pet, a flock or a shape-changing environment. Give each distinct actor a stable ID independent of costume, form and current controller. Keep assets, actions, contact points and masks under that ID. Two actors with the same rig can share a skeleton definition while keeping independent animation and materials. An alternate form belongs to the same identity.

## Choose the movement system per actor

| Body or role | What drives it | What to test in motion |
|---|---|---|
| Block avatar or humanoid | Joint pivots and rigid body pieces, secondary layers on separate controls | Sole contacts, limb reach, shoulders and pose readability |
| Pet or quadruped | Spine, shoulder and pelvis rhythm, staggered paw targets | Paw timing, weight shift, head direction, stance width |
| Long or segmented body | Arc-length spine with tangent frames, steering and trailing controls | Segment spacing, folds, roll flips, delay from head to tail |
| Flyer or swimmer | Bank and thrust through the center of mass, delayed wing or fin motion | Lift or buoyancy, clearance, ground shadow and believable turn radius |
| Machine or articulated vehicle | Mechanical axes, suspension, wheel travel, doors and passenger mounts | Wheel rotation matches distance, hard stops and rider clearance |
| Soft, fluid or transforming subject | Volume controls, shape keys, deformers and explicit transition poses | Continuity of center, contact area, volume and identity |
| Crowd or modular assembly | Reusable pieces, varied timing, shared motion rules and distinct trajectories | No synchronized clones unless intended. Keep the focus actor readable. |

Choose by motion needs, including hybrids. Build each hero asset with its relevant companion, then test the assembled cast in one common space. A subject with no legs needs an equivalent point of support or flight path. A scene with no opponent still needs a goal and visible consequences.

## Plan the interactions

For a complex cast, add `cast` and `interactions` to the project plan as in the worked example. The agent fills them in. `short.py plan` turns those entries into `checks.csv`. Treat each row as a shot to inspect, never as a passed test. Include every important change of form, attachment, support, contact, transfer and release. A single actor can also have an interaction with its own changing parts.

- **Stage the participants.** Establish relative height, travel lanes, gaze, entry and exit directions, foreground order and a silhouette or color distinction for each actor. Decide who has the viewer's attention per beat. Let the others anticipate, react or settle. Frame the space between the participants during handoffs. Test the actual camera with the UI visible.
- **Define both sides of a contact.** Name the controlling object, the receiving surface or socket and the intended contact patch. Set approach, first touch, sustained contact, release and recovery times. Set tolerances in the scene's units, scaled to the smallest visible feature. Check the receiving and moving surfaces together after constraints, modifiers and camera motion.
- **Fit changing layers.** For every combination of body, form, clothing, attached object and moving surface, identify which surfaces may touch, which must stay apart and which may be intentionally covered. Test both static fit and the swept path between poses. Give overlapping material somewhere to go. Adjust the approach, pivots, deformation, collision response or local visibility of fully occluded pieces, keyed to the change of state. Keep the unaffected silhouette intact. Restore a displaced part as soon as it is free. Check the return transition independently.
- **Transfer control cleanly.** For a pickup, release, dismount or swap, match world transforms at the handoff before switching parents or constraint weights. Maintain velocity and apparent mass. Check that an object never doubles, jumps, vanishes in open view or trails its old owner. Move effect origins and sound cues with the new owner.
- **Verify the whole sequence.** Scrub the evaluated geometry at entry, adjacent frames around first contact, the most extreme pose, release and recovery. For a fast move, inspect intermediate poses and the full contact span. A still keyframe can miss a crossing between frames. Test in a side view and the shot camera. Inspect silhouettes, contact shadows, transparent layers and depth masks. Review the final compressed clip at normal speed and in slow motion. Fix the responsible rig, simulation or edit and retest each affected actor and form.

For example, a drone catching a falling engineer needs to decelerate under load while both models keep the same connection point. When the connection breaks, the drone recoils and the engineer retains forward speed. A building growing into a living tree needs its platforms to carry stationary visitors through deformation. Both situations use the same ownership and contact checks.
