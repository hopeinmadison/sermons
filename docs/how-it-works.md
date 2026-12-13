# How it fits together

Sermon Kit is a repository your church owns. It holds your sermons as plain files, the
tools that work on them, and instructions an AI agent can follow. This page is the map.
[Ways to run it](setups.md) helps you choose a setup and
[Getting started](getting-started.md) is the steps.

## The parts

| Part | Where | What it is |
| --- | --- | --- |
| Your settings | `church.toml` | One file: your church, where your sermons come from, how the site looks, who does the work. |
| Your sermons | `data/` | One small file per sermon for its details, one for its transcript, one for its summary. See [The data format](data-format.md). |
| Your branding | `branding/` | Logo, icons and any styling of your own. |
| The agent's instructions | `AGENTS.md` and `docs/` | What an agent may change, the rules it must keep, when to ask a person, and a guide for each job. |
| The agent's own notes | `agent/` | Written by your agent: how your church's work is done, what was decided, tools it wrote, and a log of each run. A new agent can carry on from it. See [Working with an AI agent](ai-agents.md). |
| The tools | `tools/` | Programs that do the mechanical work. Today there is one, the Sermon Indexer. |
| The website | published by GitHub Pages | Built fresh from `data/` whenever something changes. Nothing on it is edited by hand. |

Recordings are not in the repository. They stay with your podcast host or on YouTube, and
the website plays them from there.

## Who does which work

The kit splits the work in two, and that split is what keeps it cheap.

**The tools do everything mechanical.** Finding new sermons, downloading and transcribing
audio, checking files, building the website. These are ordinary programs. They cost
nothing to run, give the same result every time, and need no judgement.

**A language model does only what needs judgement.** It reads each transcript once and
writes the summary, the topics and where each is taught. It can be Google's Gemini on its
free tier, or the AI agent you already use.

**Someone runs the tools.** That can be an AI agent, GitHub on a schedule, or a person
typing commands. `[weekly] run_by` in `church.toml` says which. An agent brings one thing
the others do not: it can notice that something looks wrong and tell you.

## What a sermon goes through

| Step | What happens | Done by |
| --- | --- | --- |
| Gather | The sermon is found in your feed or playlist. Its title, date, speaker and passage go in `data/sermons/`. | A tool |
| Transcribe | The audio is downloaded, turned into text with timings by Whisper, and deleted. The transcript goes in `data/transcripts/`. | A tool |
| Summarize | The transcript is read and a summary, topics and sections are written to `data/summaries/`, using only what was said. | A language model |
| Check | Every file is checked against the format, so a broken one never reaches the site. | A tool |
| Build and publish | The website is rebuilt and published. | A tool, on GitHub |

Every step does only the work that is missing, so each is safe to stop and run again.

## Why it is built this way

- **Cheap by design.** No server, no database, no paid service. A model is called once
  per sermon and never for work a program can do.
- **The church owns everything.** The sermons, the settings and the site are in the
  church's own repository, in files anyone can read.
- **Any agent can pick it up.** The instructions and the data format are written down in
  the repository, not held in one product.
- **Tools can be added.** Anything that keeps to the data format can work on the same
  sermons. An agent that publishes a recording to YouTube, Spotify and Facebook is planned.
- **Updates do not disturb your work.** Your files and the tools are kept apart, so new
  versions merge in cleanly. See [Updating](updating.md).
