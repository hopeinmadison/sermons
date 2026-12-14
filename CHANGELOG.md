# Changelog

What changed in each version of Sermon Kit, newest first, and what a church has to do
when updating. See `docs/updating.md` for how to update.

## Unreleased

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
