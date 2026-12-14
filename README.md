# Sermon Kit

A free kit for a church's sermons, made to be worked by an AI agent and to cost little or
nothing to run.

Your sermons live as plain files in a repository your church owns. The kit gives an agent
(or GitHub, or a person) the tools to gather them, transcribe them, summarize them and
publish them as a searchable website, and the instructions to do it well.

## What it can do

- **Build a searchable sermon website.** Every sermon gets a page with its full transcript,
  a short summary, its topics and the Scripture it refers to. Click any sentence and the
  recording plays from there. People can search every word ever preached, or browse by
  book of the Bible, topic and speaker.
- **Gather new sermons.** From your podcast feed or YouTube playlist, each new sermon is
  found, transcribed and summarized.
- **Give an AI agent a job it can do properly.** `AGENTS.md` tells an agent what the
  repository is, what it may change, the rules it must keep and when to stop and ask a
  person. Each job has a guide. A check catches a broken file before it is published.
- **Keep your sermons in a format any tool can use.** One small file per sermon, written
  down in [the data format](docs/data-format.md), so other tools and agents can add to it.

- **Be set up by an agent, for someone who is not technical.** A person hands
  [one message](docs/start.md) to an agent that has its own computer. The agent makes the
  church's copy with them, asks about the church, and writes down how its sermons will
  be handled.
- **Post a sermon everywhere.** A guide for an agent that takes one recording and posts it
  to YouTube, Spotify and Facebook with descriptions written from the sermon. It has been
  run once, at one church; the kit does not yet have tools for trimming or making the
  video. See [Posting a sermon everywhere](docs/publishing.md).

## Use it how you want

The kit does not care who runs it. These are the setups we have run ourselves, and what
we found. [Ways to run it](docs/setups.md) has the detail.

| Setup | Good for | Where it stands |
| --- | --- | --- |
| A coding agent on your own computer | A back catalogue of sermons; YouTube playlists; no API key at all | Tested on about 410 sermons. What we recommend for a first run. |
| GitHub alone, no agent | A podcast feed, week to week, with nobody involved | Tested on a live site. |
| An agent with its own computer | Week to week, with someone watching for mistakes | Being tested. |

They mix: a common arrangement is a coding agent for the back catalogue, then GitHub
week to week.

## What it costs, and how that is kept down

The kit itself is free, and it is built so that the things around it cost as little as
possible:

- **The tools do the mechanical work; a model is used only for judgement.** Gathering,
  transcribing, checking and building the site are ordinary programs that cost nothing to
  run. A language model reads each sermon once, to write its summary and topics.
- **Work is never done twice.** Every step does only what is missing, and stops and
  resumes cleanly.
- **Hosting is free.** The website is plain files on GitHub Pages. No server, no database.
- **Recordings are never copied.** They play from your podcast host or from YouTube.
- **Transcription runs on a computer you already have,** or on GitHub's.
- **Summaries use what you already have:** Google's free Gemini tier, or the agent you
  already use, with no API key.

## What is in your copy

Your church forks this repository. Your copy holds:

| Path | What it is |
| --- | --- |
| `church.toml` | Every setting for your church. The one file you edit. |
| `data/` | Your sermons: details, transcripts and summaries, one small file each. |
| `branding/` | Your logo, icons and any styling of your own. |
| `agent/` | What your AI agent knows about doing your church's work: how it is done, what was decided, tools it wrote, and a log of each run. |
| `AGENTS.md` | Instructions for an AI agent working in your repository. |
| `docs/` | These guides. |
| `tools/` | The tools. You should not need to change anything in here. |
| `CHANGELOG.md` | What changed in each version, and what to do when updating. |

## The tools

| Tool | What it does |
| --- | --- |
| Sermon Indexer (`tools/sermon-index/`) | Gathers sermons from a feed or playlist, transcribes and summarizes them, checks the data, and builds the website. |

More tools will sit beside it in `tools/`, all working on the same `data/`.

## Guides

Start with **[Start here](docs/start.md)**: it is one message to hand to your AI agent.
The same guides are published
at [solafide.dev/sermon-kit](https://solafide.dev/sermon-kit/).

| Guide | What it covers |
| --- | --- |
| [Start here](docs/start.md) | One message to give your AI agent, and the whole set-up procedure the agent follows with you. |
| [Notes for Meta's Muse](docs/with-muse.md) | For the agent: what we have found running the kit with Muse. |
| [Notes for xAI's GrokBot](docs/with-grokbot.md) | For the agent: what we have found running the kit with GrokBot. |
| [How it fits together](docs/how-it-works.md) | The kit's parts, who does which work, and what a sermon goes through. |
| [Ways to run it](docs/setups.md) | The setups we have tested, what each costs, and how to choose. |
| [Getting started](docs/getting-started.md) | The steps from nothing to a live site. |
| [Where your sermons come from](docs/sources.md) | Podcast feed or YouTube playlist, and what each needs from you. |
| [Your existing sermons](docs/backfill.md) | Transcribing and summarizing your back catalogue on your own computer. |
| [Working with an AI agent](docs/ai-agents.md) | What an agent needs, what to ask it, and what it does each week. |
| [Posting a sermon everywhere](docs/publishing.md) | For the agent: one recording to YouTube, Spotify and Facebook, then the website. Run once so far. |
| [Week to week without an agent](docs/weekly.md) | GitHub's schedule, or one short job by hand. |
| [The website](docs/website.md) | Its pages, and making it look like your church. |
| [Fixing things](docs/fixing-things.md) | Correcting a speaker, passage, summary or transcript; hiding a sermon; topics. |
| [Updating](docs/updating.md) | Picking up improvements later. |
| [The data format](docs/data-format.md) | The sermon files, for anyone writing a tool or agent that adds to them. |

## Scripture text

The website shows passages from the [Berean Standard Bible](https://berean.bible), which
is in the public domain. The King James Version is included too, and any Bible you have
the right to use can be added in the same format. A link out to another translation's own
website is a setting. Copyrighted translations such as the ESV are not stored, shown or
processed.

## For developers and agents

`AGENTS.md` is for an agent working in a church's repository. Each tool has its own
`AGENTS.md` describing its code and rules. Tests for the Sermon Indexer: `uv run pytest`
in `tools/sermon-index`.

Made by [solafide.dev](https://solafide.dev).
