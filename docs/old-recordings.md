# Years of old recordings, put online

> "I have years of old recordings I want online."

A folder of recordings on a disk, never posted anywhere. Each one becomes a sermon with
a transcript, a summary and topics. It is levelled, gets a slide and a video, and is
posted, so that the church's sermon website can play it and people can search all of it.

This is the example flow `archive`. Its page, with a picture, is
[flows/examples/archive.md](../flows/examples/archive.md).

If your old sermons are already on a podcast or YouTube, this is not the page: read
[A website from what you already post](website-from-posts.md).

## What happens, and who does it

| Step | What it does | Who |
| --- | --- | --- |
| `import` | Begins a record for each recording in the folder, reading the date, the title, and the speaker and passage where they are there, from each file's name. | Code |
| `level` | Brings the sound to a steady, standard loudness. | Code |
| `transcribe` | Turns the recording into a transcript of timed sentences. | Code |
| `read` | Reads the transcript: a summary, topics, the passage, a tidy title. | The agent, or Gemini |
| `slide` | Draws the sermon's picture. | Code |
| `video` | Makes a video of the slide over the audio. | Code |
| `posts` | Writes the title and description for where it is posted. | The agent, or Gemini |
| `post` | Posts it to YouTube and brings back the link. | The agent |
| `publish` | Sends the data to GitHub, which rebuilds the website. | Code |

**Why it has to be posted somewhere.** The website does not store recordings; it plays
each sermon from where the church posted it. So an old recording needs a home before it
can have a page. The example posts to YouTube, which is free and has no limit on how
much a channel holds. A podcast host works as well: name `post-podcast` in the `post`
step and write for the place `"podcast"` in the `posts` step.

## What you need

- **The recordings on the machine that does the work,** or on a disk plugged into it.
  They are linked into the kit's working folder, not copied, where the disk allows it.
- **File names that hold a date.** The date is the one thing the kit cannot work out
  from the sound. A file with no date in its name is listed and left alone.
- **The church's copy of the kit,** set up: [Start here](start.md) with an agent, or
  [Set up by yourself](by-yourself.md).
- **`ffmpeg`, and time.** Each hour of preaching takes about a minute to transcribe with
  a graphics card (a quarter of an hour to an hour without one), a few minutes to level,
  and about four minutes to make into a video.
- **An agent that can post,** signed in as the church.
  [Posting to places](publishing.md) explains.

## Set it up

```sh
cp flows/examples/archive.toml flows/archive.toml
uv sync --extra transcribe        # add --extra gpu on a machine with an NVIDIA card
```

**Tell the kit how the files are named.** Write the pattern with the words `{date}`,
`{title}`, `{speaker}` and `{passage}`, and whatever sits between them:

```toml
# config/import-archive.toml
name_pattern = "{date} - {title} - {speaker}"
date_format = "%Y-%m-%d"
speaker = "John Smith"        # for files that name no one
```

| A file named | Pattern | Date format |
| --- | --- | --- |
| `2019-04-21 - He Is Risen.mp3` | `{date} - {title}` | `%Y-%m-%d` |
| `2019-04-21 - He Is Risen - John Smith.mp3` | `{date} - {title} - {speaker}` | `%Y-%m-%d` |
| `04-21-19 He Is Risen.mp3` | `{date} {title}` | `%m-%d-%y` |
| `John Smith - Luke 24.1-12 - 2019.04.21.wav` | `{speaker} - {passage} - {date}` | `%Y.%m.%d` |

Underscores are read as spaces. A file name cannot hold a colon, so `Luke 24.1-12` and
`Luke 24_1-12` are read as Luke 24:1-12. A file that does not fit the pattern is still
taken in if its name holds a date written year first; its title is then left for the
reading step or for a person.

**Give the posting tool what it needs,** as in
[Automate the whole week](automate-the-week.md): `how` in `config/post-youtube.toml`.

```sh
uv run kit flows
uv run kit flows write
uv run kit check
```

## Work through it a batch at a time

```sh
uv run kit start archive --folder "D:\Sermons" --limit 10    # the ten oldest
uv run kit go
uv run kit next
```

- **`start`** lists what it took in, and any file it left alone because its name holds
  no date. Folders inside the folder are read too. Run it again for the next ten; a
  recording that already has a record is not taken in twice.
- **`go`** levels and transcribes, and after the reading, draws the slides and makes the
  videos.
- **The agent** reads each transcript, writes each post, and posts. With
  `read-transcript` and `write-posts` set to Gemini, only the posting is left to the
  agent.

**Do three first.** Look at the titles, the summaries and the slides with someone from
the church before doing the rest. Then time one batch and work out how long the whole
archive will take.

**Titles.** Where a file's name gave a title, it is kept. Where it gave none, the sermon
waits for a person to give one (`uv run kit set SERMON title "..."`). To have the reader
write titles from the sermons instead, put `with = { title_when_missing = "write" }` on
the `read` step, and add a pause after it so someone from the church sees them before
anything is posted.

## Where it stands

**This flow has not yet been run on a real archive.** What has been done:

- Reading file names and taking in a folder, on files made for the kit's tests.
- Levelling, transcribing, reading, a plain slide and a video, each on real sermons.
- Posting needs a church's own account, and has not been run through these tools.

Start with a handful, with the person watching, and with
`visibility = "unlisted"` in `config/post-youtube.toml` until they have seen the first
ones. Write what you find in `agent/hurdles.md`.

## Make it yours

- **Old video recordings:** they work as they are. `make-video` uses a recording that is
  already a video as the sermon's video.
- **The recordings are whole services:** add the steps that find and cut out the sermon,
  from [A sermon video out of the live stream](from-a-live-stream.md).
- **The church says yes to each batch:** add a pause before `post`.
- **Subtitles:** add a `make-subtitles` step after `transcribe`, and make `post` come
  after it.
- **Anything else:** [Your own flow](your-own-flow.md).
