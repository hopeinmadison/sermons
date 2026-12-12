# Sermon Kit

Free tools for a church's sermons. Your sermons live as plain files in a repository your
church owns, and the tools in it turn them into something people can use.

## What it can do

- **Build a searchable sermon website.** Every sermon gets a page with its full transcript,
  a short summary, its topics and the Scripture it refers to. Click any sentence and the
  recording plays from there. People can search every word ever preached, or browse by
  book of the Bible, topic and speaker.
- **Gather new sermons by itself.** Point it at your podcast feed or YouTube playlist. It
  finds each new sermon, transcribes it and writes the summary.
- **Run with nobody involved, or be run by an AI agent.** GitHub can do the weekly work on
  a schedule. Or an AI agent with its own computer can do it, and tell you when something
  looks wrong.
- **Keep your sermons in a format any tool can use.** One small file per sermon, written
  down in [the data format](docs/data-format.md), so other tools and agents can add to it.

Planned, not built yet: an agent that takes one recording dropped in a folder and
publishes it to YouTube, Spotify and Facebook with a description written from the sermon.

## What it costs

Nothing. The website is plain files hosted free on GitHub Pages. There is no server and no
database. Recordings are never copied; they play from your podcast host or from YouTube.
Transcription runs on your own computer or on GitHub's, and summaries use Google's free
Gemini tier or an AI agent you already have.

## What is in your copy

Your church forks this repository. Your copy holds:

| Path | What it is |
| --- | --- |
| `church.toml` | Every setting for your church. The one file you edit. |
| `data/` | Your sermons: details, transcripts and summaries, one small file each. |
| `branding/` | Your logo, icons and any styling of your own. |
| `tools/` | The tools. You should not need to change anything in here. |
| `docs/` | These guides. |
| `AGENTS.md` | Instructions for an AI agent working in your repository. |
| `CHANGELOG.md` | What changed in each version, and what to do when updating. |

## The tools

| Tool | What it does |
| --- | --- |
| Sermon Indexer (`tools/sermon-index/`) | Gathers sermons from a feed or playlist, transcribes and summarizes them, checks the data, and builds the website. |

More tools will sit beside it in `tools/`, all working on the same `data/`.

## Guides

Start with **[Getting started](docs/getting-started.md)**. The same guides are published
at [solafide.dev/sermon-kit](https://solafide.dev/sermon-kit/).

| Guide | What it covers |
| --- | --- |
| [How it fits together](docs/how-it-works.md) | The pieces, the steps a sermon goes through, and the two ways to run them. |
| [Getting started](docs/getting-started.md) | What you need, and the steps from nothing to a live site. |
| [Where your sermons come from](docs/sources.md) | Podcast feed or YouTube playlist, and what each needs from you. |
| [Your existing sermons](docs/backfill.md) | Transcribing and summarizing your back catalogue on your own computer. |
| [Week to week](docs/weekly.md) | How each new sermon gets onto the site. |
| [Running it with an AI agent](docs/agents.md) | Handing the weekly work to an agent, and what it needs. |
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
