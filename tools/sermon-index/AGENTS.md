# AGENTS.md: the Sermon Indexer

Instructions for agents using or changing the Sermon Indexer, the tool in
`tools/sermon-index/`. It is one tool in Sermon Kit. Read `AGENTS.md` at the top of the
repository first; its rules apply here too. To help someone set up a site for their
church, follow the guides in `docs/` at the top of the repository, starting with
`docs/getting-started.md`.

An agent working for a church uses this tool and does not change it. The parts below
about the code are for the people who maintain it.

Run every command below from this folder (`tools/sermon-index`).

## What this is

The tool that gathers a church's sermons and builds its website: a static-site generator
that turns a church's sermons (a podcast RSS feed or a YouTube
playlist) into a searchable archive: full transcripts, AI summaries, topics, a Scripture
index, and a player that jumps to the moment a passage or phrase was spoken. No server and
no database. Hosted on GitHub Pages, rebuilt by GitHub Actions. Audio and video are never
stored; they play from the podcast host or from YouTube.

Each church has its own copy of the whole repository and edits `church.toml` at its top.
The church's sermons are in `data/` there, in the format described in
`docs/data-format.md` at the top of the repository. Other tools and agents may read and
write them too.

## Stack

Python 3.12 managed with uv, Jinja2 templates, yt-dlp for YouTube (with deno, which uv
installs with it), faster-whisper (`large-v3-turbo`) for transcription, Gemini free tier for summaries, Pagefind for client-side search, plain CSS
and vanilla JS. No front-end framework and no build tooling beyond Python; keep it that way
unless the maintainer asks otherwise.

## Commands

```sh
uv sync                                        # CPU only
uv sync --extra gpu                            # with CUDA libraries for an NVIDIA GPU
uv run pytest                                  # tests
uv run python -m sermons.sync                  # feed or playlist -> data/sermons/
uv run python -m sermons.transcribe --limit 1  # audio -> data/transcripts/
uv run python -m sermons.summarize --only <id> --dry-run
uv run python -m sermons.check                 # data/ against the format in docs/, and agent/ for private details; changes nothing
uv run python -m sermons.build                 # -> dist/, then Pagefind
uv run python -m sermons.build --no-pagefind   # faster, no search index
uv run python -m http.server -d ../../dist 8000   # view the built site
uv run python -m sermons.config weekly.run_by  # print one setting
```

Every step only does missing work, so each is safe to run again. `--only <id>` on
transcribe and summarize overwrites that sermon's file.

Note: `summarize --dry-run` still calls the model; it only skips saving. With a key in
`.env` it spends quota. To check a prompt without a call, use `system_text()` and
`sermon_prompt()` from `sermons.summarize` in a short script.

## Working on another church's site

`SERMONS_HOME` points every command at another church's folder, which holds that church's
`church.toml`, `data/`, `branding/` and `dist/`. The default is the repository this tool
sits in. The Bibles (`bible/` here) always come from this tool. `.env` is read from the
church's folder, then from the repository this tool sits in.

```sh
SERMONS_HOME=../../../another-church uv run python -m sermons.sync
```

In the Sermon Kit repository itself, `data/` holds only `topics.json`.

## YouTube sources

- Sync lists the playlist, then asks YouTube about each new video only, with a pause
  between requests. Private, deleted, members-only, upcoming and live videos are skipped
  and tried again next run.
- Transcribe downloads the audio with yt-dlp, runs Whisper, and deletes the audio.
  YouTube's own captions are not used.
- **YouTube refuses video requests from GitHub Actions and other hosted servers.** Only
  the playlist listing works there. Sync and transcribe for a YouTube source need a home
  or office connection: a local run, or a Tailscale exit node in CI (not built yet). When
  a request is refused, the sermon is left pending and the run carries on.
- The sermon page shows a YouTube embed. `sermon.js` wraps the `<audio>` element and the
  embed in one small player interface. If the browser will not start the video from a
  click on the transcript, the video is left ready at that time and scrolled into view
  for the viewer to press play.
- A YouTube record has `youtube_id` and an empty `audio_url`. Older records need no change.

## Settings

Everything church-specific is in `church.toml` at the top of the repository: church name and town, site
title and URL, wordmark, colours, fonts, the source (RSS feed and "listen on" link), the
displayed Bible and the link out, who does the weekly work (`[weekly] run_by`), transcription and inference providers and models, and
summary preferences. Code reads it with `sermons.config.settings()`. Do not hard-code a
church's details anywhere else. A missing file, a missing required key or an unknown
provider stops with a plain message.

Look: `[branding] theme` picks a preset from `sermons/themes.py`; `[branding.style]` sets
the sermon list style (rows or cards), corner radius, label shape, letter case, logo height
and page width; `[branding] stylesheet` adds a church CSS file; `[branding] templates`
names a folder of replacement page templates. Prefer these over editing `style.css` or the
built-in templates for one church, so updates keep merging cleanly.

Branding files: `[branding] assets` names a folder (relative to `church.toml`; `branding` in the starter) whose
files are copied over `sermons/static/` in the build: `favicon.svg`, `favicon.ico`,
`apple-touch-icon.png`, `share.png` and the logo. `[branding] logo` is the header logo's
file name. The Speakers page, nav link and search filter appear only when more than one
person has preached.

Paths stay in `sermons/__init__.py`. Defaults for optional keys are in `sermons/config.py`.
If you add a key, give it a default there, document it in both `church.toml` at the top of
the repository and `church.example.toml` here (the tests read the second, and the two are
kept the same in the starter), add a line to `CHANGELOG.md`, and bump `schema`
only for a change that old files cannot be read with.

Three pluggable parts, each a small package with a `PROVIDERS` dict (name in `church.toml`
to module) and one implementation so far:

- `sermons/sources/`: `rss` and `youtube`. A source returns the sermon records sync
  writes, and fetches a sermon's audio for transcription.
- `sermons/transcription/`: `whisper`. Returns `duration` and sentence `segments`.
- `sermons/inference/`: `gemini` and `agent`. `generate(system, prompt) -> str`. With
  `agent`, summarize writes prompts to `.agent/` in the site folder and waits; an agent
  writes each answer beside its prompt; summarize is then run again. Tasks (only
  `summarize` today) can have their own provider and model.

Run `uv run pytest` and a build after changing code. A build with `--no-pagefind` is enough
to catch template errors; run the full build before saying search works.

## Layout

Paths are inside `tools/sermon-index/` unless they start with `../../`, the top of the repository.

| Path | Contents |
| --- | --- |
| `../../church.toml` | All church settings (see Settings above). |
| `church.example.toml` | The same file as the starter ships it, showing every setting. The tests read it. |
| `sermons/__init__.py` | Path constants only, including `SERMONS_HOME`. |
| `sermons/config.py` | Reads and checks `church.toml`; defaults; `secret()` reads keys from the environment or `.env`. |
| `sermons/sync.py` | Writes sermon records from the source; parses speaker and passage from the description. |
| `sermons/sources/` | Sermon sources. `rss.py` reads a podcast feed; `youtube.py` reads a playlist with yt-dlp. |
| `sermons/transcribe.py` | Gets audio from the source and transcribes it, resumable. |
| `sermons/transcription/` | Transcription providers. `whisper.py` (faster-whisper); the Whisper hint is built from `church.toml`. |
| `sermons/summarize.py` | Summary, topics and timed sections; builds the prompt from `church.toml`. |
| `sermons/inference/` | Language-model providers. `gemini.py`. |
| `sermons/build.py` | Renders every page, applies colours and fonts to `style.css`, overlays the church's assets, writes `latest.json`, runs Pagefind. |
| `sermons/bible.py` | Scripture reference parser. References are parsed at build time, never stored. |
| `sermons/readings.py` | Detects Scripture read aloud, by comparing against the translations in `[bible] match` (BSB, KJV, ASV). |
| `sermons/topics.py` | Reads the topic list and the tags the summarizer returns. |
| `sermons/fetch_bible.py` | Downloads the three public-domain Bibles to `bible/`. |
| `sermons/check.py` | Checks `church.toml` and every data file against `../../docs/data-format.md`. Reads every text file in `../../agent/` for keys, passwords, sign-in codes, email addresses, phone numbers and private links (`PRIVATE`), and reports each as an error without repeating it. |
| `sermons/templates/`, `sermons/static/` | Jinja templates, `style.css`, `search.js`, `sermon.js`, icons, share image. |
| `bible/` | The three public-domain Bibles, one JSON file each. |
| `../../data/` | `sermons/`, `transcripts/`, `summaries/` (one JSON file per sermon), `topics.json`, `overrides.json`. |
| `../../docs/` | The guides for churches, and `data-format.md`, the format every tool shares. Published at solafide.dev/sermon-kit. |
| `../../branding/` | The church's own icons, logo, stylesheet and templates. |
| `tests/` | pytest tests for the reference parser, the reading detection, the config loader, the YouTube source, transcribe's handling of failed downloads, the data check, and `SERMONS_HOME`. |
| `../../.github/workflows/site.yml` | Reads `[weekly] run_by`; sync, transcribe, summarize and commit when it is `actions`; then check, build and deploy to Pages. |

A sermon id is `<date>-<title-slug>` and is the file name in every `data/` folder.

## Rules for this tool

The rules in `AGENTS.md` at the top of the repository apply. These are this tool's own:

- **Never spend the Gemini quota on a push.** In the workflow, transcribe and summarize run
  only on the schedule or a manual run, never on `push`. Keep that condition.
- **A failed summary must not block a deploy.** The summarize step is `continue-on-error`.
- **A broken data file must block a deploy.** The check step runs before the build, so the
  published site stays as it was until the file is fixed.
- **The prompts are the tool's, not the agent's.** With `[inference] provider = "agent"`
  an agent answers each prompt file exactly as written. It does not rewrite the prompt,
  add its own instructions, or ask the church how summaries, topics or sections should
  be done. What a church may vary is in `church.toml` and `data/topics.json`.
- **Summaries use only what is in the transcript.** No added doctrine, quotes or details.
  The same pass may trim a title (remove a Scripture reference or the church's name) and
  name the anchor passage or mark the sermon topical; it must not reword a title. With
  `[summarize] title_from = "image"` it may instead copy the title shown in the sermon's
  picture; it must not compose one.
- **No front-end framework and no build tooling beyond Python**, unless the people who
  maintain the tool ask for it.
