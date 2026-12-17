# Connect your assistant to Roblox Studio

Read this before the first Studio job on a machine, or when the Studio tools are missing.

Roblox Studio ships its own MCP server. It drives an open Studio that is signed in as you, so it needs no API key.

## Turn it on in Studio
1. Open the Assistant panel.
2. Press the "..." button, then "Manage MCP Servers".
3. Turn on "Enable Studio as MCP server".
4. Open the "Quick connect" list and turn on your client. Claude Code, Claude Desktop and Codex CLI are on that list,
   with Cursor, Gemini CLI, Visual Studio Code and Antigravity.

A green indicator under "Enable Studio as MCP server" counts the connected clients.

## Add it by hand
Use this when your client is not on the Quick connect list, or you want the server in your own config. Roblox's own
guide gives the exact command for each system: [Studio MCP server](https://create.roblox.com/docs/studio/mcp). On
Windows it is a small `mcp.bat` file that Studio installs in Roblox's own folder; on macOS it is a program inside the
Studio app. With that command in hand:

Claude Code, one line:
```
claude mcp add Roblox_Studio -- <the command from Roblox's guide>
```
On macOS that is:
```
claude mcp add Roblox_Studio -- /Applications/RobloxStudio.app/Contents/MacOS/StudioMCP
```
Codex, in `~/.codex/config.toml`:
```
[mcp_servers.Roblox_Studio]
command = "<the program>"
args = ["<its arguments, one per entry>"]
```
On macOS that is:
```
[mcp_servers.Roblox_Studio]
command = "/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP"
```
Any client that reads a JSON config takes the `Roblox_Studio` entry from Roblox's guide as it is, inside its
`mcpServers` list.

## Check it
- Studio shows the green indicator with one client or more.
- Your assistant lists the Studio tools, and `list_roblox_studios` answers with your open places.

## If the tools are missing
- Restart Studio and the client. A client installed while Studio was open needs a Studio restart.
- Check the path and, in a JSON config, the commas between entries.

## Permissions
Uploads, products and other Open Cloud calls need rights you grant yourself in Studio, per game: MCP Permissions in
the Assistant settings. The assistant cannot grant itself anything, and a refused call means asking you, never
working around it.
