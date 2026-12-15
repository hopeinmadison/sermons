# A sermon video out of the live stream

> "We live stream, and I want a clean sermon video out of the stream."

The church streams its whole service to YouTube. After the service, the kit finds where
the sermon starts and stops, cuts it out, levels the sound, and posts it as a video of
its own with a slide for a thumbnail and subtitles. The stream can then be unlisted, and
the church's sermon website plays the sermon.

This is the example flow `live-stream`. Its page, with a picture, is
[flows/examples/live-stream.md](../flows/examples/live-stream.md).

## What happens, and who does it

| Step | What it does | Who |
| --- | --- | --- |
| `import` | Reads the playlist of live streams and begins a record for each new one. | Code |
| `fetch` | Downloads the stream's video. | Code |
| `transcribe` | Transcribes the whole service. | Code |
| `read` | Reads the transcript: finds where the sermon starts and stops, and writes its summary, topics, passage and title. | The agent, or Gemini |
| `check-the-cut` | **A pause.** Someone looks at where the sermon was found to start and stop. | A person |
| `cut` | Trims the video to the sermon. The transcript's times are moved to match, so nothing is transcribed twice. | Code |
| `level` | Brings the sound to a steady, standard loudness. | Code |
| `slide` | Draws the sermon's picture, used as the video's thumbnail. | Code |
| `subtitles` | Writes a subtitle file from the transcript. | Code |
| `posts` | Writes the title and description for YouTube. | The agent, or Gemini |
| `video` | Marks the cut recording as the sermon's video. | Code |
| `post` | Posts the sermon to YouTube and brings back the link. | The agent |
| `hide` | Unlists the stream, so people find the sermon and not the whole service. | The agent |
| `publish` | Sends the data to GitHub, which rebuilds the website. | Code |

## What you need

- **The church's copy of the kit,** set up: [Start here](start.md) with an agent, or
  [Set up by yourself](by-yourself.md).
- **A machine on a home or office connection,** with `ffmpeg` installed. YouTube refuses
  downloads from GitHub and other hosted servers. A whole service at full quality is one
  to three gigabytes, so it needs the disk space and a connection that can carry it.
- **An agent that can post to YouTube and change a video there,** signed in as the
  church's channel. [Posting to places](publishing.md) explains.
- **A playlist that the streams land in.** YouTube can add every stream to a playlist
  automatically; the kit reads that playlist.

## Set it up

```sh
cp flows/examples/live-stream.toml flows/live-stream.toml
uv sync --extra transcribe --extra youtube     # add --extra gpu with an NVIDIA card
```

```toml
# config/import-youtube.toml
playlist = "https://www.youtube.com/playlist?list=..."     # the live streams
since = "2026-12-01"                                       # the day to begin from
```

**Set `since` before the first run.** Without it, every past stream in the playlist is
brought in, downloaded and cut. With it, anything streamed before that day is left
alone. To do some older services as well, move the day back.

```toml
# config/post-youtube.toml
how = """
Through the agent's YouTube connection, on the church's channel. Upload the video, set
the title and description from the wording, the thumbnail from the sermon's picture,
and add the subtitle file.
"""
playlist = "https://www.youtube.com/playlist?list=..."     # the sermons, if there is one
```

```toml
# config/hide-stream.toml
action = "unlist"          # or "private", or "delete"
how = "In YouTube Studio, on the church's channel: the stream's Details, Visibility."

[setup]
church_agreed = true       # only once the church has said its streams may be hidden
```

Ask the church before setting that last line. Some churches keep the whole service up
on purpose. If this one does, delete the `hide` step and change `publish` to come after
`post`.

In this flow the stream is the place named `stream` in each sermon's record, and the
sermon's own video is the place named `youtube`. The flow's steps already say so.

```sh
uv run kit flows
uv run kit flows write
uv run kit check
```

## After each service

```sh
uv run kit go --start
uv run kit next
```

`go --start` finds the new stream, downloads it and transcribes it. Then:

1. **The reading.** The agent does `uv run kit do latest read`, or `go` did it already if
   `read-transcript` is set to Gemini.
2. **The pause.** `uv run kit show latest` gives the bounds it found, in seconds from the
   start of the stream. Check them against the video. If they are off:

   ```sh
   uv run kit set latest bounds '{"start": 1680, "end": 4370}'
   ```

   Then `uv run kit pass latest check-the-cut --by "the person who checked"`.
3. `uv run kit go` cuts, levels, draws the slide and writes the subtitles. Cutting a video
   encodes it again, which takes from a few minutes to half an hour.
4. **The agent writes the post and posts it:** `uv run kit do latest posts`, then
   `uv run kit do latest post`.
5. **The agent unlists the stream:** `uv run kit do latest hide`. The job first makes
   sure the sermon plays somewhere else.
6. `uv run kit go` pushes, and the sermon's page is live.

Until the stream is hidden, the website can play the sermon straight from the stream: the
record keeps how far into the stream the sermon starts, so clicking a sentence still
plays the right moment.

## Where it stands

**This flow has not yet been run from start to finish.** What has been done:

- Importing from one church's live playlist, and downloading real YouTube recordings as
  audio, on a home connection.
- Cutting, levelling, grabbing a frame and making subtitles, on short videos made for
  the kit's tests. Not yet on a real service.
- Finding the sermon inside a whole service was done by the earlier version of the kit
  on twenty real services. On this version it is covered by tests only.
- Posting to YouTube and hiding a stream need a church's own channel, and have not been
  run.

Do the first one with the person watching, with `visibility = "unlisted"` in
`config/post-youtube.toml`, and leave the `hide` step until the posted sermon has been
seen. Write what you find in `agent/hurdles.md`.

## Make it yours

- **The church says yes before it is posted:** add a pause after `posts` and `slide`, and
  make `post` come after it, as the weekly example does.
- **A faster cut:** `copy = true` in `config/cut-recording.toml` cuts without encoding
  again. The video then starts at the nearest key frame before the sermon, which can be
  several seconds early.
- **A second or two of room:** `lead_in` and `lead_out` in the same file keep that many
  seconds before and after.
- **Audio for a podcast as well:** add a `post-podcast` step after `level`.
- **The title is on a slide at the start of the stream:** add a `grab-frame` step and a
  `read-picture` step before `read` ([The tools](tools.md)).
- **Anything else:** [Your own flow](your-own-flow.md).
