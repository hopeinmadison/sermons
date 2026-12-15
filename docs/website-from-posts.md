# A website from what you already post

> "I already post my sermons, and want the website and the other tools."

Keep posting your sermons exactly as you do now, to a podcast or to YouTube. The kit
reads what is there. Every sermon gets a transcript, a summary and topics, and a page on
a website your church owns, where people can search every word that has been preached,
browse by book of the Bible, topic and speaker, and click any sentence to hear it.

This is the example flow `website`. Its page, with a picture, is
[flows/examples/website.md](../flows/examples/website.md).

## What happens, and who does it

| Step | What it does | Who |
| --- | --- | --- |
| `import` | Reads the podcast feed (or the YouTube playlist) and begins a record for each sermon it finds: title, date, speaker, passage, picture, and where it plays. | Code |
| `fetch` | Downloads the recording into `work/` on the machine doing the work, so it can be transcribed. | Code |
| `transcribe` | Turns it into a transcript of timed sentences. | Code |
| `read` | Reads the transcript: a summary, topics, the passage, a tidy title. | The agent, or Gemini |
| `publish` | Sends the data to GitHub, which rebuilds the website. | Code |

The recordings are never put in the repository. The website plays each sermon from your
podcast host or from YouTube.

## What you need

- **Your sermons online:** a podcast with an RSS feed (Spotify for Creators, Buzzsprout,
  Subsplash and most other hosts give you one), or a YouTube playlist of sermons.
- **The church's copy of the kit,** set up: [Start here](start.md) with an agent, or
  [Set up by yourself](by-yourself.md).
- **A machine to transcribe on.** Any computer works. With a graphics card an hour of
  preaching takes about a minute; without one, from a quarter of an hour to an hour.
- **Something to read each transcript:** the agent you already use, or a free Gemini key
  ([Settings](settings.md), "Who answers a thinking step").

**A podcast feed is the easier of the two.** It can be read and downloaded from
anywhere. YouTube refuses requests for a video's details and its audio from GitHub and
other hosted servers, so a YouTube playlist has to be worked on from a home or office
connection.

## Set it up

```sh
cp flows/examples/website.toml flows/website.toml
uv sync --extra transcribe        # add --extra gpu on a machine with an NVIDIA card
```

**For a podcast,** give the feed's address:

```toml
# config/import-podcast.toml
feed = "https://example.org/your-feed.xml"
# For a church with one regular preacher, when the episodes do not name one:
speaker = "John Smith"
```

**For a YouTube playlist,** change the first step of `flows/website.toml` to
`tool = "import-youtube"`, run `uv sync --extra youtube` as well, and give the playlist:

```toml
# config/import-youtube.toml
playlist = "https://www.youtube.com/playlist?list=..."
```

**Name the website** in `config/sermon-index.toml`: its `title`, its `url`, and where
people follow your sermons (`listen_label`, `listen_url`). [The website](website.md) has
the rest, including making it look like your church.

```sh
uv run kit flows          # "ready", or what is still needed
uv run kit flows write
uv run kit check
```

## The first sermons

Start with a few, so you can see the whole thing work before the back catalogue:

```sh
uv run kit start website --limit 3     # three to begin with
uv run kit go                          # fetch and transcribe them
uv run kit next                        # the reading is waiting
```

From a podcast, `--limit 3` takes the three newest episodes. From a playlist it takes the
first three in the playlist's own order, which may be the oldest.

The agent then does each `read` step (`uv run kit do SERMON read`;
[Working with an AI agent](ai-agents.md) shows how), or `go` does them itself when
`read-transcript` is set to Gemini.

Look at the result before anyone else does:

```sh
uv run kit build --no-pagefind
uv run python -m http.server -d dist 8000      # then open http://localhost:8000
```

When it looks right, `uv run kit go` once more pushes it, and GitHub publishes the site.

## The rest of the back catalogue

```sh
uv run kit start website               # every sermon in the feed or playlist
```

Every sermon now has a record, and as soon as that is pushed, each has a page with its
title, its date and its player. The transcripts and summaries then fill in, as many at a
time as you like:

```sh
uv run kit go --limit 10               # the ten newest that are not finished
```

- **Not everything?** `since = "2020-01-01"` in the import tool's settings leaves out
  whatever was posted before that day.
- **Time one first.** Multiply by how many there are, and tell whoever is waiting.
- **It can stop and start.** Each sermon picks up where it left off, and a step that is
  done is never done again.
- **Downloaded recordings stay in `work/`,** one folder a sermon, until you delete them.
  Once a sermon has finished the flow its folder is no longer needed, and a few hundred
  sermons are several gigabytes.
- **A long YouTube playlist takes a while to import:** each new video is looked up two
  seconds apart, so that YouTube does not refuse. `--limit 20` on `start` takes the
  first twenty.

## Each week

```sh
uv run kit go --start
```

It looks for new sermons, then does everything a program can do. With an agent doing the
reading, the agent runs this, does the `read` step, and runs it again. With Gemini doing
the reading, this one command is the whole week, and it can be put on a schedule so that
nobody runs it at all: [Running it on a schedule](on-a-schedule.md).

## Where details come from

The kit reads the speaker and the passage from the first lines of each episode's or
video's description, in forms like these:

```
John Smith - Matthew 12:15-21
Pastor John Smith | Ephesians 6:10-20
```

A passage named in a YouTube video's title is read too. What it cannot find it leaves
empty, and the reading step fills in the passage from the sermon itself when the
preacher names one.

A wrong speaker or passage is put right with
`uv run kit set SERMON speaker "John Smith"` ([Fixing things](fixing-things.md)). A
person's word is never overwritten by a later import. Correcting the description where
you posted it is worth doing as well, so the two agree.

## Where it stands

- **The website** has been built from three churches' real sermons: a podcast of about
  370, and two YouTube playlists of about 20 each.
- **On this version of the kit:** importing was run against one church's live feed and
  another's live playlist; fetching against a real podcast episode and real YouTube
  videos; transcribing and reading against real sermons, with an agent and with Gemini.
- **Not yet run:** this flow end to end on GitHub with nobody there. The pieces have
  each been run; the schedule has not.

## Make it yours

- **Pictures for sermons that have none:** add a `slide-plain` step after `read`, as in
  [Fill the gaps](fill-the-gaps.md).
- **Titles like "Sunday Service, June 14":** when the real title is on the video's
  thumbnail, set `title_from = "picture"` in `config/read-transcript.toml`.
- **You push by hand:** delete the `publish` step, and commit and push the folder
  yourself.
- **Taking over the posting too:** that is [Automate the whole week](automate-the-week.md).
  The sermons already here stay as they are.
