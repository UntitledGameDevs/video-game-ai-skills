# roblox-studio

A Claude Code skill for working in Roblox Studio through Roblox's own Studio MCP server, the safe way.

Think of lending someone your workshop. They use the one bench you pointed at, they look at what they made before saying it works, and they tidy up before they leave.

With the connector your AI plays the game itself, sees the bug and fixes it. In our race, the same fix took 46
seconds with the connector and over five minutes of copy and paste.

The AI that follows the skill reads `SKILL.md`. This page is for people.

## What it does
1. Connects your assistant to Studio. Claude and Codex are both covered, with the exact setup lines.
2. Finds your own Studio window by its exact name and leaves every other window alone.
3. Checks whether the place is already open before opening it.
4. Pushes the change while stopped, presses Play, and asks the game questions in Luau.
5. Takes pictures, reads every one, and counts what should be there.
6. Judges motion and effects from a slowed recording.
7. Fixes what it found and runs the whole test again until a full run is clean.
8. Stops Play and closes up. It never publishes.

## What you need
- Roblox Studio, signed in.
- An assistant that speaks MCP: Claude Code, Claude Desktop, Codex CLI or another client.

## What is in the folder
- `SKILL.md`: the steps the AI follows.
- `references/connect.md`: how to connect your assistant to Studio.

## What it will not do
- Publish your game.
- Touch a Studio window that is not the one you named.
- Upload, generate or buy anything on your account unless you asked for that exact thing.

Back to the [Roblox section](../README.md).
