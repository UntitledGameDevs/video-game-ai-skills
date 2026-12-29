# Video Game AI Skills

Skills that teach an AI coding assistant how to make video games.

A skill is a folder of instructions and small tools. You drop it into your project, and your assistant knows how to do that job the way we do it: the steps, the checks, and the mistakes to avoid.

Made by Untitled Game Devs. We build these for our own games and share the ones that work.

## Choose what you want to make

Skills are grouped by game or engine. Each group has its own page.

| Section | What is inside |
|---|---|
| [Roblox](roblox/README.md) | Skills for making Roblox games: avatars, creatures, rigs, exports, studs and a prompt-driven Short |
| [3D](3d/README.md) | The shared 3D jobs any model-making skill runs: the builder run, concept views, the model check, the detail polish and the UV paint |

More sections come as we make more kinds of games.

## How to install a skill

These steps are for Claude Code. Other assistants that read skill folders work the same way.

1. Download this repo, or just the folder of the skill you want.
2. Copy that skill's folder into `.claude/skills/` in your project.
3. Copy the skills it calls beside it. A skill that runs other skills names them on a `calls:` line at the top of its `SKILL.md`, and its README lists them with links.
4. Start a new chat in the project and ask for the job in plain words. The skill loads on its own.

Every skill folder has two files you can read first:

- `README.md` is for people. It says what the skill does, what it needs, and what it will not do.
- `SKILL.md` is for the assistant. It holds the actual steps.

## Skills that run skills

A job that several skills share is written once, as its own skill. A making skill then says "Run `builder-run` with ..." as one step, and that skill does the job. So every skill stays short, and a fix to a shared job reaches every skill that runs it.

## Community

Questions, requests and things you made with these: join the Untitled Game Devs Discord at [discord.gg/n2EWZfJmDs](https://discord.gg/n2EWZfJmDs).

## Licence

Our own skills are free to use, change and share, in free and paid games alike, under the [MIT licence with the Commons Clause](LICENSE). What you make with them is yours. The one thing you may not do is sell the skills themselves, or a product or service whose value comes mainly from them.

Some skills build on other people's work. Those parts keep their own terms. [SOURCES.md](SOURCES.md) lists every skill with where it came from and which licence applies.

## Changes

See [CHANGELOG.md](CHANGELOG.md).
