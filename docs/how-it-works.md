# How it fits together

Sermon Kit is a repository your church owns, holding your sermons as plain files and the
tools that work on them. This page is the map. [Getting started](getting-started.md) is
the steps.

## The pieces

| Piece | Where | What it is |
| --- | --- | --- |
| Your settings | `church.toml` | One file: your church's name, where your sermons come from, how the site looks, who does the weekly work. |
| Your sermons | `data/` | One small file per sermon for its details, one for its transcript, one for its summary. See [The data format](data-format.md). |
| Your branding | `branding/` | Logo, icons and any styling of your own. |
| The tools | `tools/` | Programs that read and write the above. Today there is one, the Sermon Indexer. |
| The website | built into `dist/`, published by GitHub Pages | Made fresh from `data/` every time something changes. Nothing is edited there by hand. |

Recordings are not in the repository. They stay with your podcast host or on YouTube, and
the website plays them from there.

## What happens to a sermon

1. **Gather.** The sermon appears in your podcast feed or YouTube playlist. Its title,
   date, speaker and passage are written to `data/sermons/`.
2. **Transcribe.** The audio is downloaded, turned into text with timings by Whisper, and
   deleted. The transcript goes in `data/transcripts/`.
3. **Summarize.** A language model reads the transcript and writes a short summary, the
   topics, and where each topic is taught. It uses only what was said. That goes in
   `data/summaries/`.
4. **Check.** The files are checked against the format, so a broken one never reaches the
   site.
5. **Build and publish.** The website is rebuilt and published.

Every step does only the work that is missing, so each is safe to run again.

## Two ways to run it

`[weekly] run_by` in `church.toml` says who does steps 1 to 3.

| | `"actions"` | `"agent"` |
| --- | --- | --- |
| Who does the work | GitHub, on a schedule | An AI agent with its own computer, or a person |
| Suits | A podcast feed | A YouTube playlist, or a church that wants someone watching |
| Summaries written by | Google's Gemini, free tier | The agent itself |
| What GitHub does | Everything | Checks and rebuilds when something is pushed |
| Guide | [Week to week](weekly.md) | [Running it with an AI agent](agents.md) |

Either way the steps and the files are the same, so a church can change its mind later.

## Why it is built this way

- **Free to run.** No server, no database, no paid service.
- **The church owns everything.** The sermons, the settings and the site are in the
  church's own repository, in files anyone can read.
- **Tools can be added.** Anything that keeps to the data format can work on the same
  sermons. An agent that publishes a recording to YouTube, Spotify and Facebook is planned.
- **Updates do not disturb your work.** Your files and the tools are kept apart, so new
  versions of the tools merge in cleanly. See [Updating](updating.md).
