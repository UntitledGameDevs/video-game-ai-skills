# 3D skills

Skills for making 3D game models with an AI coding assistant. These are the shared jobs: any model-making skill runs them by name, so each job is written once.

| Skill | What it does |
|---|---|
| [builder-run](builder-run/README.md) | Sets up and runs the builder agent: the run folder, the questions first, starting and resuming, the log check. |
| [concept-views](concept-views/README.md) | Draws a model's concept one view per picture on locked cameras, and checks the views agree. |
| [model-check](model-check/README.md) | Checks a build against its views from the same cameras, films it turning, and knows when to stop. |
| [detail-polish](detail-polish/README.md) | Hair, muscles and small details, built after the big forms and checked up close. |
| [uv-paint](uv-paint/README.md) | Paints any model through its UV map: the pattern checked first, the painting checked back on the model. |

## How they fit together

A making skill, such as the two in the [Roblox section](../roblox/README.md), holds only what is its own: the look and the build. For everything else it says "Run `builder-run` with ..." and that skill does the job.

So install a making skill together with the skills it calls. Each `SKILL.md` names them on a `calls:` line at the top, and `builder-run` checks they are all there before a run starts.

Back to the [front page](../README.md).
