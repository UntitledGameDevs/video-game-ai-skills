---
name: roblox-studio
description: Works in Roblox Studio through Roblox's own Studio MCP server, the safe way. Connects the assistant, touches only your own Studio window, pushes code, plays, reads every picture and closes up after. Use when the user says "connect to Studio", "test it in Studio", "run it in Roblox", "take a picture of the game", "does it work in game", or before any Studio step of another skill. Not for publishing a game, which stays with the user.
---

# Work in Roblox Studio

A Studio job done in your own window only, every picture read, Play stopped, the window closed again, and an exact
account of what was seen and what was not.

## Takes
- What the user wants seen or changed, in their words.
- The exact name of the place to work in.

## Gives back
- The change made or the look taken, with each picture read and counted.
- A report in the shape under "Done means".

## Rules that always hold
- **Only your own window** [prose]: the place the user named for this job. Never touch, focus, minimize or close any
  other Studio window, whoever opened it.
- **Exact name only** [prose]: pick the window from `list_roblox_studios` by its exact place name (and place id when
  two share a name). Never match on part of a name. Every later call carries that window's `studio_id`.
- **One copy** [prose]: check whether the place is already open before opening it. The server's list can miss a
  window that is open, so also check the operating system's own process list.
- **A playtest you did not start is the user's** [prose]: call `get_studio_state` first, and never stop a Play you
  did not start.
- **A picture is evidence only if it was read** [prose]: open every picture, say what is in it, and count what
  should be there.
- **The front faces the camera** [prose]: an imported model can come in turned half a turn. Place it, check its
  front in a picture, and turn it half a turn (`CFrame.Angles(0, math.pi, 0)`) if it faces away, before any
  picture of it counts.
- **Roblox's guides before guessing** [prose]: for an API or a Studio step you are unsure of, call
  `list_roblox_skills`, then `get_roblox_skill`, and follow Roblox's current guide over memory.
- **Never publish** [prose]: publishing stays with the user. `save_place` saves a version and never publishes; use
  it only when the user asked for a save.
- **Nothing made, bought or sent on the user's account unasked** [prose]: the generate, upload, insert and Open Cloud
  tools act on the user's account. Use one only when the user asked for that exact thing. An upload is permanent
  and needs the MCP permissions the user grants in Studio; an uploaded model counts only once it has been
  inserted into the place and checked there.
- **Files own the code in a synced project** [prose]: in a Rojo or Script Sync project, edit the files on disk; an
  edit made only in Studio is overwritten by the next sync.

## Before you start
- Roblox Studio, signed in, with the place open or ready to open.
- The Studio MCP server connected to your assistant: [connect](references/connect.md). Check: your assistant lists
  the Studio tools, and `list_roblox_studios` answers.

## Steps
Copy this checklist and tick it as you go.

1. **Name the job and the window.** Write down, from the user's words, what you are about to look at or change, and
   the exact place name.
   Check: the line is written and it quotes the user.
2. **Find your window.** Call `list_roblox_studios`. If the place is listed, take its `studio_id`. If it is not, check
   the operating system's process list for a Studio window with that name before opening anything; open it only if
   it is truly not open, then list again.
   Studio's window title also carries the file's folder: match on the place name, never on part of the title.
   Check: exactly one window carries the place's exact name, and you hold its `studio_id`.
   If the list is empty: call it again; an empty list is not proof that nothing is open.
3. **Read the state.** Call `get_studio_state`.
   Check: you know whether it is in Edit or Play, and whether a running Play is yours.
4. **Push the change while stopped.** Stop your own Play first. In a synced project, change the files on disk and let
   the sync carry them in. Otherwise find the code with `script_grep` or `script_search`, read it with
   `script_read`, and change it with `multi_edit` (small find-and-replace edits on the live script), never by
   rewriting a whole script through Luau.
   Check: reading the script back (`script_read`) shows the change.
   If Edit refuses with "Edit datamodel is not available in Play mode": Play is still running; stop it, then push.
5. **Play.** Call `start_stop_play` to start, then `get_studio_state` until the Server and Client exist. Then wait
   in Luau for what the test needs (the player's character, a folder that has children), never a fixed sleep.
   Check: the state says Play is running and the thing you waited for exists.
6. **Ask the game.** Run Luau with `execute_luau` on the right side: Edit for code and the saved place, Server for
   the world, Client for the camera and the player. The code must `return` its answer:
   what is printed is not shown to you. Keep each run short, and read state through instances and attributes, since
   each run gets its own copy of every module and keeps nothing between calls. A run is stopped at its `timeout`
   (300 seconds unless you set it, at most 900), and a reply is cut at about 8,000 characters, so split long jobs
   and read big results in pieces. Pass big data in as a Luau long string, `[==[ ... ]==]`, so nothing needs
   escaping.
   Check: each call returned the value you asked for, whole.
7. **Take the picture and read it.** Keep the Studio window shown, never minimized. Aim first: `screen_capture` can
   aim a single still itself with `camera_position` and `look_at_position`; for a series, pin the camera every frame
   with a RenderStep binding (Studio takes a camera set once back after each step). Every call needs its own
   `capture_id`. Open each picture, say what is in it, and count what should be there with a Luau count
   (`GetDescendants`) as well as by eye.
   Check: for every picture you can say what is in it and the count matches.
   If a picture is black, empty or tiny: the window is minimized, covered or shrunk; show it again and retake.
   If a picture shows something other than what you aimed at: retake it before reading anything into it.
8. **Judge motion and effects from a recording.** Particle effects do not draw in `screen_capture`, and a still
   proves nothing about a one-second move. Record with `video_capture` on the Client: call it with `is_start` true,
   run the action (hold it with a `task.wait` on the Server), then call it with `is_start` false; it hands back the
   video's file path. Slow the game five to twenty times for fast moves and read the video frame by frame. When a
   few stills answer the question, take stills: they cost far less.
   Check: you watched the recording, and can name the frames where the move starts, peaks and ends.
9. **Read the console.** Call `get_console_output` once the scripts have had their chance to run (after the wait
   in step 5); straight after Play it can still be empty.
   Check: no new error from your change, or each one is named in the report.
10. **Fix and run it all again.** If a picture, a count or the console shows something wrong, stop your Play, fix
    it (step 4), and run steps 4 to 9 again in full, not only the part that failed.
    Check: the last full run is clean, with no step skipped.
11. **Stop and close up.** Stop your Play and confirm with `get_studio_state`. Close only your own window, and only
    if you opened it.
    Check: Play is stopped, and every other Studio window is still open.
12. **Report.** Say exactly what was seen and what was not, in the shape under "Done means".
    Check: every line is filled in.

## Working fast
- Run the whole loop back to back in one turn: Play, console, Stop, read the script, edit, Play, console, picture,
  Stop. No pause to explain between calls. In our race the same fix took 46 seconds this way.
- Ask the cheap question first: `get_studio_state` or `inspect_instance` before a heavy Luau run.
- Search before reading: `script_grep` finds the line, `script_read` reads only the script that holds it.

## Done means
The last full run clean, Play stopped, your own window handled as the user wants, every picture read and counted.
Report in exactly this shape:
```
Job: <one sentence>
Window: <the place's exact name; opened by you, or already open>
Seen: <each picture or recording by name, and what reading and counting it showed>
Not seen: <what was not checked: a real phone, a gamepad, two players>
Left: <Play stopped; your window closed or left open as asked; other windows untouched>
```

## Gotchas
- Matching a window on part of its name drives someone else's Studio -> two places can share a prefix -> exact name,
  then the `studio_id` on every call.
- Studio opened again and again until it crashed -> each empty window list was read as "not open" -> the list can
  lose an open window: check the operating system's process list before every open, and never open a second copy.
- A Luau run printed the answer and nothing came back -> only the returned value is shown -> `return` it.
- A switch set in a Luau run never reached the game -> each run has its own copy of every module -> set a workspace
  attribute and read that in the game.
- A long Luau run froze Studio and dropped the connection -> a run blocks Studio until it yields -> work in chunks of
  about 1,000 items with one `task.wait()` each.
- A Luau run ended in a time-out error -> each run stops at its `timeout` (300 seconds unless set) -> split the job,
  or set a longer `timeout` up to 900.
- The console came back empty right after Play -> the scripts had not run yet -> wait for a condition, then read.
- A player joined and a script never set them up -> on a slow join, PlayerAdded can fire before the script
  connects -> also handle every player already in `Players:GetPlayers()`.
- A test move of the player was undone -> the game moves players itself on join -> move the player from the
  Client side, after the join has settled.
- A big result came back cut off -> a reply is cut at about 8,000 characters -> read it in pieces, a few items at a
  time.
- A bare "Unknown error" came back and the change had still run -> read the target back before any retry.
- A black or grey picture -> Studio does not draw while minimized, covered or with the display off -> show the window
  and retake.
- An effect looked missing in a still -> `screen_capture` draws no ParticleEmitters -> judge effects from a slowed
  recording.
- The camera jumped back between calls -> the default camera takes it back -> pin the test camera every frame with a
  RenderStep binding, not one CFrame set.
- The camera stayed frozen after a picture -> an aimed capture can leave it Scriptable -> set `CameraType` back to
  Custom before playing on.
- Text on a BillboardGui was missing from a picture -> some UI does not draw in captures -> read the text with Luau
  instead of reporting it missing.
- An imported model faced away from the camera -> a GLB can come in turned half a turn about its up axis -> place
  it, check its front in a picture, and turn it (`CFrame.Angles(0, math.pi, 0)`) if it faces away.
- An imported model came in grey -> its texture upload can fail while the mesh succeeds -> check the textures after
  an import, not only the mesh.
- An upload was reported as working and never showed in the game -> an upload is only a file on Roblox -> insert
  it into the place and check it there before calling it done.
- Something a script put into the place was gone after reopening -> the window was never saved -> install it again on
  each fresh open, or save on the user's word.

## Example
Request: "push it and let me see the new crate", in a place named CrateLab. The line "the new crate in the drum, 12
of them" is written down from the user's words.
```
list_roblox_studios              -> CrateLab is listed; its studio_id is kept
get_studio_state                 -> Edit, nothing playing
(the changed file is saved on disk; the sync carries it in)
start_stop_play is_start=true    -> Play running
execute_luau Server: return #workspace.Drum:GetChildren()   -> 12
screen_capture capture_id=crate camera_position + look_at_position on the drum
                                 -> crate.png, opened and read: 12 crates counted, front facing the camera
get_console_output               -> no new errors
start_stop_play is_start=false   -> stopped
```
The report:
```
Job: see the new crate in the drum
Window: CrateLab, already open
Seen: crate.png, read: 12 crates counted, matching the Luau count, front facing the camera
Not seen: a real phone, a gamepad, two players
Left: Play stopped; CrateLab left open as it was; other windows untouched
```

## Limits and hand-offs
- Publishing, and anything that costs Robux or changes the live game, stays with the user.
- One client at a time: for two players, use Studio's own Test with a server and clients, and say what was not
  checked.
- Tool names can change between Studio releases: trust the tool list your assistant shows over this page.
