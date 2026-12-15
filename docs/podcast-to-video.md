# A podcast that posts video too

> "I have a podcast, and want to start posting video too."

The church already has an audio podcast, and it carries on exactly as it is. Each
episode gets a slide with its title, passage and speaker, becomes a video with
subtitles, and is posted to YouTube. The sermon website then offers each sermon to
listen to or to watch.

This is the example flow `podcast-to-video`. Its page, with a picture, is
[flows/examples/podcast-to-video.md](../flows/examples/podcast-to-video.md).

## What happens, and who does it

| Step | What it does | Who |
| --- | --- | --- |
| `import` | Reads the podcast feed and begins a record for each new episode. | Code |
| `fetch` | Downloads the episode's audio. | Code |
| `transcribe` | Turns it into a transcript of timed sentences. | Code |
| `read` | Reads the transcript: a summary, topics, the passage, a tidy title. | The agent, or Gemini |
| `slide` | Draws the sermon's picture from its title, passage, speaker and date. | Code |
| `video` | Makes a video of the slide over the audio. | Code |
| `subtitles` | Writes a subtitle file from the transcript. | Code |
| `posts` | Writes the title and description for YouTube. | The agent, or Gemini |
| `post` | Posts the video to YouTube and brings back the link. | The agent |
| `publish` | Sends the data to GitHub, which rebuilds the website. | Code |

The slide is drawn after the reading, so it shows the tidied title and the exact
passage.

## What you need

- **A podcast with an RSS feed.**
- **The church's copy of the kit,** set up: [Start here](start.md) with an agent, or
  [Set up by yourself](by-yourself.md).
- **A machine with `ffmpeg` installed.** Making the video takes about four minutes for
  an hour of audio on a laptop.
- **An agent that can post to YouTube,** signed in as the church's channel.
  [Posting to places](publishing.md) explains.

## Set it up

```sh
cp flows/examples/podcast-to-video.toml flows/podcast-to-video.toml
uv sync --extra transcribe        # add --extra gpu on a machine with an NVIDIA card
```

```toml
# config/import-podcast.toml
feed = "https://example.org/your-feed.xml"
since = "2026-12-01"          # make videos for episodes posted from this day on
```

**Decide about the episodes that are already out, before the first run.** The import
brings in everything in the feed that it has not seen, and the flow then makes and posts
a video for each.

- **Only from now on:** set `since` to today.
- **The last few as well:** set `since` to the day of the oldest one you want.
- **All of them:** leave `since` out, and see "Episodes that are already out" below.

```toml
# config/post-youtube.toml
how = """
Through the agent's YouTube connection, on the church's channel. Upload the video, set
the title and description from the wording, the thumbnail from the sermon's picture,
and add the subtitle file.
"""
```

**Make the slide yours.** It works with nothing set, in the church's colours from
`church.toml`. A background picture, a font and a logo go in `resources/slide-plain/`
and are named in `config/slide-plain.toml`:

```toml
# config/slide-plain.toml
background_picture = "sanctuary.jpg"
logo = "logo.png"
show = ["passage", "speaker"]
```

Try it on one sermon and look at the result in `data/pictures/`:

```sh
uv run kit use slide-plain latest
```

**Choose what the website shows first,** in `config/sermon-index.toml`: `player = "audio"`
or `"video"`, and `switch = true` to offer a button for the other.

```sh
uv run kit flows
uv run kit flows write
uv run kit check
```

## Each time an episode is out

```sh
uv run kit go --start
uv run kit next
```

`go --start` finds the new episode, downloads it and transcribes it. The agent does the
`read` step; `go` then draws the slide and makes the video and the subtitles; the agent
writes the post and posts it; and a last `go` pushes. With `read-transcript` and
`write-posts` set to Gemini, only the posting is left for the agent.

## Episodes that are already out

With `since` left out, the first import begins a record for every episode in the feed.
Work through them a few at a time:

```sh
uv run kit start podcast-to-video      # every episode gets a record
uv run kit go --limit 5                # the five newest that are not finished
```

Decide with the church how far back to go before starting. A place may limit how many
videos one account can post in a day, and we have not measured YouTube's.

## Where it stands

**This flow has not yet been run from start to finish.** What has been done:

- Importing from a church's live feed, and downloading a real episode.
- Transcribing, reading, a plain slide, a video made from real sermon audio and a slide,
  and subtitles, each on real sermons.
- Posting to YouTube needs a church's own channel, and has not been run through this
  tool.

Do the first one with the person watching, and with `visibility = "unlisted"` in
`config/post-youtube.toml` until they have seen it.

## Make it yours

- **The church says yes first:** add a pause before `post`, as the weekly example does.
- **Facebook as well:** add `"facebook"` to the places on the `posts` step, and a
  `post-facebook` step beside `post`.
- **A slide with its own artwork:** name `slide-designed` in the `slide` step.
- **Uneven sound from week to week:** add a `level-audio` step after `fetch`, and make
  `video` come after it.
- **Anything else:** [Your own flow](your-own-flow.md).
