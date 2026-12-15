# Changelog

What changed in each version of Sermon Kit, newest first, and what a church has to do
when updating. See `docs/updating.md` for how to update.

## 0.3.0: a church's own, and products (December 2026)

A church can now make its own pieces of sermon data, tasks, tools, checks and products,
in the kit's formats and in a folder of its own. The website has been set apart from
the tools as a product, with guides of its own. `docs/updating.md`, "Moving from 0.2 to
0.3", says what to do; for most churches it is `uv run kit migrate` and nothing else.

### What a church has to do

- Run `uv run kit migrate` after merging. It moves any tool of the church's own from
  `tools/` to `custom/tools/`, renames its settings and resources, and changes its name
  in the church's flows and records. A church with no tools of its own has nothing
  moved.
- A tool of the church's own is now called with `custom-` in front:
  `tools/slide-church/` becomes the tool `custom-slide-church`. Tell the church's agent.
- A flow step that named the tool `sermon-index` must be deleted. Building the website
  is no longer a step of a flow.

### What changed

**`custom/`: what a church makes for itself** (`docs/custom.md`).

- `custom/tools/`: the church's own tools. They were folders in `tools/` beside the
  kit's; `tools/` now holds only the kit's, and `uv run kit check` reports anything
  else there.
- `custom/tasks/`: a task of the church's own, for a job the kit has no task for.
  Before, a tool could only do one of the kit's tasks.
- `custom/pieces/`: a piece of sermon data of the church's own, kept on the sermon's
  record and held to its shape as strictly as the kit's.
- `custom/checks/`: a rule of the church's own that `uv run kit check` holds every
  sermon to, as an error or a warning. `uv run kit checks` lists them.
- `custom/products/`: something else made from the sermon data.
- Everything in `custom/` is called with `custom-` in front of its name, so it can never
  collide with something the kit has or later gains.

**Products** (`docs/how-it-works.md`). A tool changes a sermon's data; a product only
reads it. The website, the Sermon Indexer, is a product: it has moved from
`tools/sermon-index/` to `products/sermon-index/`, the task `build-the-website` is gone,
and its guides are its own (`products/sermon-index/README.md`), published at
solafide.dev/sermon-indexer. `uv run kit build` builds every product, and
`uv run kit build NAME` one. `uv run kit products` lists them.

**Sections of your own on a sermon's page.** `[[blocks]]` in `config/sermon-index.toml`
adds a section to every sermon's page that shows one piece of the sermon's data, the
church's own pieces included (`products/sermon-index/docs/sections.md`).

**Shaping what an agent is asked** (`docs/settings.md`). Beside the settings a prompt
has blanks for, every tool an agent does now has the setting `instructions`, given to
the agent after the tool's prompt, and a church can replace a tool's prompt with its
own in `config/<tool>.prompt.md`. `uv run kit tool NAME --prompt` prints what the agent
is asked.

**Tools.**

- `make-video` has the setting `keyframe_seconds` (10 by default), for podcast hosts
  that refuse a video whose key frames are far apart.
- `write-posts` has the setting `per_place`, which gives one place its own voice, its
  own title pattern, or both.
- `post-podcast` has the setting `send`: `"audio"`, or `"video"` for a host that takes
  video.

**The check.** A sermon that finished a flow the church has since deleted is no longer
warned about.

**Guides.** `docs/contributing.md` is now `docs/custom.md`, rewritten. `docs/website.md`
has become the Sermon Indexer's guides. `docs/with-muse.md` no longer says to try
`git push` first; `docs/flows.md` warns about `go --start` with more than one starting
flow; `docs/automate-the-week.md` says how to cut a whole service.

## 0.2.0: tasks, tools and flows (December 2026)

The kit has been rebuilt around the whole of what a church does with a sermon, not only
the website. `docs/how-it-works.md` is the overview; this entry says what changed for a
church that was already using it.

### Since it was first released

- **15 December 2026: a tool no longer says whether it has been tested.** The `tested`
  line is gone from every `tool.toml`, from `uv run kit tool` and from `docs/tools.md`.
  A tool of your own that still has the line works as before: the line is ignored, and
  can be deleted.
- **14 December 2026: the website is built and published in two jobs.** A church's
  move to this version showed why. Published in the same job that built it, a site could be
  refused in the instant after it was uploaded ("No artifacts named github-pages were
  found"), and running the failed job again built and uploaded a second copy, which
  GitHub refused as well ("Multiple artifacts named github-pages"). Publishing is now a
  job of its own, and **Re-run failed jobs** runs it alone. A church that already has
  0.2.0 gets this by updating (`docs/updating.md`); there is nothing else to do.

### What changed

**The shape of it.** Four ideas now hold everything together:

- A sermon's **record** holds every piece known about it, and what filled each piece.
- A **task** is one job done on a sermon, with a contract: what it needs and what it
  hands back.
- A **tool** does a task: a program, a job for the agent, or a person handing something
  over. There are 22, each in its own folder in `tools/` (`docs/tools.md`).
- A **flow** is a church's job written down: the tools in order, with pauses for people.
  Six examples come with the kit (`flows/examples/`), and `uv run kit plan` drafts one.

**One set of commands,** run from the top of the repository:

| Before, from `tools/sermon-index` | Now |
| --- | --- |
| `uv run python -m sermons.sync` | The flow's first step. `uv run kit go --start` looks for new sermons and does every step a program can. |
| `uv run python -m sermons.transcribe` | The step that uses the tool `transcribe`. |
| `uv run python -m sermons.summarize` | The step that uses the tool `read-transcript`. |
| `--only <id>` | `uv run kit do SERMON STEP --again` |
| `uv run python -m sermons.check` | `uv run kit check` |
| `uv run python -m sermons.build` | `uv run kit build` |
| Editing `data/overrides.json` | `uv run kit set SERMON PIECE VALUE` (`docs/fixing-things.md`) |

**Settings.** `church.toml` keeps `[church]` and `[branding]`. Every other section has
moved to the tool it belongs to, as `config/<tool>.toml`, and each tool carries its own
defaults. Files a tool needs go in `resources/<tool>/` (`docs/settings.md`).

**The data** is in format 2 (`docs/data-format.md`). A sermon's summary, topics and
sections are in its record, so `data/summaries/` is gone. Where it is posted is under
`places`. Each piece notes whether a person, a program or an agent gave it, and a
person's word is never replaced by a tool. `data/overrides.json` is gone. Sermon ids, and
so every address on the website, are unchanged.

**New work the kit can do:** take in a recording, level it, cut the sermon out of a
whole service, grab a frame, draw a slide, make a video, make subtitles, write the words
for each post, post to YouTube, a podcast and Facebook (as jobs for the agent), hide a
live stream, import a folder of old recordings, and push the result.

**An agent is the language model.** Where a step needs judgement, the kit writes the job
to a file, the agent answers in a file, and the kit checks the answer against the
task's contract. Google's Gemini can answer in the agent's place
(`answered_by = "gemini"`). `docs/ai-agents.md` has the whole of it.

**`agent/`.** `agent/flow.md` is retired: the flow in `flows/` is the job, and the kit
writes its page. `agent/tools/` is retired: a church's own tool goes in `tools/`
(`docs/contributing.md`). `decisions.md`, `hurdles.md`, `setup.md` and `log/` stay.

**The website** keeps its pages and its addresses. It now reads where a sermon plays
from `places`, so a sermon posted as both audio and video shows one first with a button
for the other (`player` and `switch`), and a place marked hidden is no longer played
from. Its settings moved from `[site]`, `[source]` and `[bible]` in `church.toml` to
`config/sermon-index.toml`. `[features]` is gone; its settings belong to the tools.

**GitHub** now only checks the data and publishes the website when something is pushed.
The schedule that gathered sermons no longer ships, and the workflow no longer needs a
`GEMINI_API_KEY` secret or permission to write to the repository.
`docs/on-a-schedule.md` has the ways to start the work, one of them GitHub on a clock.

**The licence** is MIT.

**The guides** are rewritten from scratch. `README.md` is the front door: who the kit is
for, then every guide. Guides that are gone, and where to look now:

| Gone | Now |
| --- | --- |
| `docs/getting-started.md` | `docs/start.md` (with an agent) and `docs/by-yourself.md` (by hand) |
| `docs/setups.md` | The "Ways to use it" guides, from `docs/automate-the-week.md` to `docs/your-own-flow.md` |
| `docs/sources.md` | `docs/website-from-posts.md` and `docs/settings.md` |
| `docs/weekly.md` | `docs/automate-the-week.md` and `docs/on-a-schedule.md` |
| `docs/backfill.md` | `docs/old-recordings.md` and `docs/fill-the-gaps.md` |
| `tools/sermon-index/AGENTS.md`, `tools/sermon-index/church.example.toml` | `AGENTS.md`, `docs/contributing.md`, and `uv run kit tool NAME` |

### What a church does

1. **Update, then move your data and settings** with `uv run kit migrate`.
   `docs/updating.md`, "Moving from the earlier layout", has every step. Keep your own
   `church.toml` when the merge asks; the move reads your settings from it.
2. **Decide what starts the work.** If GitHub used to gather your sermons on a schedule,
   it has stopped. `docs/on-a-schedule.md` has the choices.
3. **Before the first `uv run kit go --start`,** read about `since` in
   `docs/website-from-posts.md`, so the import does not reach further back than you want.
4. **If an agent runs your work,** have it read `AGENTS.md` and `agent/README.md` again,
   write the steps in `agent/flow.md` into a flow with you, and move any tool from
   `agent/tools/` into `tools/`.
5. **Run commands from the top of the repository** from now on.

## 0.1: the earlier layout

These entries are the history of the layout before 0.2.0, newest first. Much of what
they describe (`agent/flow.md`, `data/overrides.json`, `tools/sermon-index/` as the place
to run commands, the guides they name) has since been replaced; see above.

### A page for each agent, and three rules from the first agent-led set-up

- What we have found with each agent has moved out of `docs/start.md` into
  `docs/with-muse.md` and `docs/with-grokbot.md`. Start here is still the one link a person
  gives their agent; stage 1 now sends the agent to its own page.
- `agent/flow.md` is now the only place a step of the work is described.
  `agent/decisions.md` records changes and why, and each entry names the parts of
  `flow.md` rewritten for it, in the same commit.
- Stage 9 of `docs/start.md` says what counts as proven: the real action, with a file of
  the real size, with nobody helping, stopping only short of what the public sees.
- `docs/publishing.md` has more of what we found at each site.

**What a church does:** nothing is required. If an agent already runs your work, ask it
to read `AGENTS.md` and `agent/README.md` again.

### `agent/setup.md`: an agent keeps itself replaceable

The agent's folder has one more file, `agent/setup.md`: everything outside the
repository that the work depends on (the agent's own set-up, accounts, connections, keys
by name, programs, files kept elsewhere, what starts the work each week) and how to put
each back. `AGENTS.md` has a new section, "Stay replaceable", and stage 9 of
`docs/start.md` ends with a test: could another agent do next Sunday's sermon from the
repository and one person alone?

**What a church does:** nothing is required. If an agent already runs your work, ask it
to read `AGENTS.md` again and write `agent/setup.md`.

### Keys are made again, not backed up

`AGENTS.md` and `docs/start.md` now tell an agent that every key, token or id it makes
is written up the same day in `agent/setup.md` as the exact steps that made it, so that
another agent, or the same one after losing its machine, can make it again. The key
itself still never goes in the repository. (An earlier version of this entry told
agents to back keys up in the church's storage; that advice is withdrawn.)

**What a church does:** nothing is required.

### `agent/hurdles.md`, and when an agent may write a tool that posts

The agent's folder has one more file, `agent/hurdles.md`: every snag it has hit doing the
church's work and the way round it, read at the start of each session.

`docs/publishing.md` and `docs/start.md` now say what to do when an agent's own
connection shows a person an approval card for every post or save. A card that blocks
the work does not suit most churches for long, so the agent finds each such step at
set-up and replaces it: with a tool from the kit if there is one, otherwise with a small
tool of its own for that one step, which must refuse to post twice. A card stays only
where the person has asked to keep it.

**What a church does:** nothing is required.

### A rule for agents: the tools decide how the website's content is made

`AGENTS.md` now says that a sermon page's transcript, summary, topics and timed sections
are made by the kit's commands and prompts, that an agent answers a prompt exactly as
written, and that it does not ask the church how those should be done. A church's say
over them is the settings in `church.toml` and the list in `data/topics.json`.

**What a church does:** nothing is required. If you use an agent, ask it to read
`AGENTS.md` again.

### Start here: set-up by an agent, for someone who is not technical

A new guide, `docs/start.md`, is the way in. A person sends one message to an AI agent
that has its own computer; the agent reads the guide and does the set-up with them: a
GitHub account and the church's copy, questions about the church, a choice of how its
sermons will be handled, one sermon from start to finish, then the back catalogue. It
also says what we have found with each agent we have tried.

A second new guide, `docs/publishing.md`, is for an agent that takes one recording and
posts it to YouTube, Spotify and Facebook. It comes from one real run.

**What a church does:** nothing is required.

### The agent keeps what it knows in `agent/`

A new top-level folder, `agent/`, holds what a church's AI agent knows about doing that
church's work: how the work is done (`flow.md`), what was decided and by whom
(`decisions.md`), tools the agent wrote (`tools/`), and a log of each run (`log/`).
`AGENTS.md` tells the agent to read it at the start of a session and to write it as it
works. `agent/README.md` has the formats. This is so a church can change agents without
losing how its work is done, and so someone can see what happened when a thing goes
wrong.

Because a church's repository is public, `check` now reads every text file in `agent/`
and reports a key, password, sign-in code, email address, phone number or link to a
private file as an error. It finds the obvious ones only.

**What a church does:** nothing is required. If you use an agent, ask it to read
`AGENTS.md` again. Its next run will start the folder.

### The project is now called Sermon Kit

The project as a whole is Sermon Kit: a church's sermons as plain files, and the tools
that work on them. The Sermon Indexer keeps its name and is one of those tools, in
`tools/sermon-index/`. The project's repository moved to
`github.com/solafide-dev/sermon-kit`; GitHub redirects the old address.

**What a church does:** nothing is required. If you added an `upstream` remote by hand,
point it at the new address:
`git remote set-url upstream https://github.com/solafide-dev/sermon-kit.git`.

### The guides are rewritten

Every guide in `docs/`, the `README.md` and both `AGENTS.md` files were rewritten for the
new shape of the project.

| Before | Now |
| --- | --- |
| `docs/look.md` | `docs/website.md`, which also describes the site's pages and Scripture. |
| "An agent does it" in `docs/weekly.md` | `docs/ai-agents.md` |
| (none) | `docs/how-it-works.md`, an overview, and `docs/setups.md`, the setups we have tested. |

### The repository is rearranged around the church's data

A church's repository now holds its settings, its sermons and its branding at the top,
with the tools in `tools/`. Nothing about the built site changes: a test church's site
came out file-for-file the same before and after.

**What moved**

| Before | Now |
| --- | --- |
| `site.toml` | `church.toml` |
| `sermons/`, `tests/`, `pyproject.toml`, `uv.lock` | `tools/sermon-index/` |
| `data/bible/` | `tools/sermon-index/bible/` |
| `docs/` | Still `docs/`, with `data-format.md` added. |
| `AGENTS.md` (about the code) | `tools/sermon-index/AGENTS.md`. The top-level `AGENTS.md` is now for a church's agent. |
| `notes/` | Removed. Notes about building the tools are no longer part of a church's copy. |
| An assets folder of any name | `branding/` in a new copy. An existing folder keeps working. |

`data/` stays where it was and its format is unchanged.

**What a church with an older copy does**

1. Merge the new version (`docs/updating.md`).
2. Rename `site.toml` to `church.toml`. The settings inside are read as before. If you
   skip this, every command stops and says so.
3. Run commands from `tools/sermon-index` from now on, for example
   `cd tools/sermon-index` then `uv sync` and `uv run python -m sermons.build`.
4. Optional: move your assets folder to `branding/` and set `[branding] assets = "branding"`.
5. If you edited `.github/workflows/site.yml`, keep your schedule lines and take the rest
   from the new version.

### Added

- `[weekly] run_by` in `church.toml`: `"actions"` (GitHub gathers, transcribes and
  summarizes on a schedule; the default, and how every site worked before) or `"agent"`
  (an AI agent or a person does that work and pushes; GitHub only rebuilds). The workflow
  reads it. See `docs/weekly.md` and `docs/ai-agents.md`.
- `uv run python -m sermons.check`: checks `church.toml` and every data file, and changes
  nothing. The workflow runs it before each build, so a broken data file stops the deploy
  and leaves the published site as it was.
- `docs/data-format.md`: the data files written down, so other tools
  and agents can write them.
- Sermon records may carry `source_file` (the recording's original file name) and
  `published_to` (links where it was published). Sync keeps both.
- `tools/sermon-index/church.example.toml`: every setting as the starter ships it, to
  compare your own `church.toml` with.
- A "Save transcript as PDF" button on sermon pages, and a print layout.
- For churches that record whole services: `[features] sermon_only` and
  `[summarize] title_from = "image"`. See `docs/sources.md`.
- `sync --limit N`, to start with part of a back catalogue.

### Changed

- The guides now say to fork the project, so updates arrive with GitHub's "Sync fork".
- The workflow is named "Gather sermons and publish the site".
- `.env` is read from the church's folder first, then from the repository the tool sits in.
- Files ending in `.md` and a `templates` folder inside the assets folder are no longer
  copied into the built site.

### Fixed

- Transcribe no longer fails with a divide-by-zero when a transcription finishes within
  one clock tick.
