# Automate the whole week

> "I want to automate every part of my weekly sermon publishing."

Someone hands over Sunday's recording. That is the only thing a person has to do, apart
from saying yes before it goes out. The recording is levelled and transcribed; the
sermon is summarized and tagged with topics; a slide, a video and subtitles are made;
the words for each post are written; and the sermon goes up on YouTube, the podcast and
Facebook, and onto the church's sermon website.

This is the example flow `weekly`. Its page, with a picture of every step, is
[flows/examples/weekly.md](../flows/examples/weekly.md).

## What happens, and who does it

| Step | What it does | Who |
| --- | --- | --- |
| `take-in` | Begins the sermon's record from the recording. | A person hands it over |
| `level` | Brings the sound to a steady, standard loudness. | Code |
| `transcribe` | Turns the recording into a transcript of timed sentences. | Code |
| `read` | Reads the transcript: a summary, topics, the passage, a tidy title. | The agent |
| `slide` | Draws the sermon's picture from its title, passage, speaker and date. | Code |
| `subtitles` | Writes a subtitle file from the transcript. | Code |
| `video` | Makes a video of the slide over the audio. A recording that is already a video is used as it is. | Code |
| `posts` | Writes the title and words for each place. | The agent |
| `approve` | **A pause.** Someone from the church looks at the title, the summary, the slide and the posts. | A person |
| `youtube`, `podcast`, `facebook` | Posts to each place, and brings back the link. | The agent |
| `publish` | Sends the sermon's data to GitHub, which rebuilds the website. | Code |

Levelling and transcribing run side by side, and nothing is posted until the pause has
been passed.

## What you need

- **The church's copy of the kit,** set up: [Start here](start.md) with an agent, or
  [Set up by yourself](by-yourself.md).
- **A machine that does the work,** with `ffmpeg` installed. An agent's own computer, or
  yours. An hour of preaching takes about a minute to transcribe with a graphics card,
  and from a quarter of an hour to an hour without one.
- **An agent that can post,** signed in as the church in each place. Posting is the one
  part of this that a program in the kit does not do: the agent does it with its own
  connections or browser. [Posting to places](publishing.md) explains, and has what we
  found at each site.
- **A way for the recording to reach the machine:** a shared folder, a message, a form.
  That is the church's to choose.

## Set it up

```sh
cp flows/examples/weekly.toml flows/weekly.toml
uv sync --extra transcribe        # add --extra gpu on a machine with an NVIDIA card
```

**Make the flow fit.** Open `flows/weekly.toml`. If the church does not post to one of
the three places, delete that place's step, take its name out of `after` on the `publish`
step, and take it out of the list on the `posts` step:

```toml
[steps.posts]
tool = "write-posts"
after = ["read"]
with = { places = ["youtube", "podcast"] }
```

**Give each tool what only the church can.** One small file for each, in `config/`:

```toml
# config/write-posts.toml
voice = "Plain and warm. Say what the sermon is about and invite people to listen."
```

```toml
# config/post-youtube.toml
how = """
Through the agent's YouTube connection, on the church's channel (not a personal one).
Upload the video, set the title and description from the wording, add the subtitle
file, set the thumbnail to the sermon's picture.
"""
```

`how` is written once, with the church, the first time the agent posts there as a trial.
`config/post-podcast.toml` and `config/post-facebook.toml` are the same.
[Posting to places](publishing.md) goes through the trial.

Other settings worth a look, all optional: preachers' names as a hint for transcription
(`config/transcribe.toml`), the slide's background, font and logo
(`config/slide-plain.toml`), and how the summary refers to the preacher
(`config/read-transcript.toml`). `uv run kit tool NAME` shows each tool's settings.

**See what is still missing:**

```sh
uv run kit flows          # says "ready", or lists what each step still needs
uv run kit flows write    # writes the flow's page, with its picture
uv run kit check
```

## Each week

```sh
uv run kit start weekly --file "path/to/Sunday.wav"
uv run kit go
uv run kit next
```

- **`start`** takes in the recording. Only the file is needed. Give what you know with
  it and it is kept as a person's word: `--title "The Good Shepherd"`,
  `--speaker "John Smith"`, `--passage "John 10:1-18"`, `--date 2026-03-08`. With no
  date, this flow takes the most recent Sunday.
- **`go`** levels the sound, transcribes and writes the subtitles. Then it has nothing
  left that a program can do, because the next step is the agent's.
- **`next`** says what is waiting, with the command for each.

Then, in order, with `uv run kit go` between them to let the programs run:

1. **The agent reads the transcript.** `uv run kit do latest read` writes the job; the
   agent writes its answer; the same command again saves it.
   [Working with an AI agent](ai-agents.md) shows this in full. If nobody gave a title,
   the reader writes one here, and the church sees it at the pause.
2. `uv run kit go` draws the slide and makes the video.
3. **The agent writes the posts:** `uv run kit do latest posts`.
4. **The pause.** The agent shows the person the title, the summary, the slide and each
   post's words (`uv run kit show latest` lists them; the slide is
   `data/pictures/<id>.jpg`). A wrong title or speaker is put right with
   `uv run kit set latest title "..."`. When they say yes:

   ```sh
   uv run kit pass latest approve --by "the pastor" --note "by email"
   ```

5. **The agent posts** to each place: `uv run kit do latest youtube`, and so on. Each job
   says exactly what to upload and what to hand back.
6. `uv run kit go` pushes the data. A few minutes later the sermon's page is live.

An agent working alone does all of this itself, and comes to a person only at the pause.

## What a person does

- Hands over the recording.
- Says yes at the pause, in whatever way the church chose: in the chat, or by replying
  to an email ([Posting to places](publishing.md), "Approval by email").

## The first week

Do the first real week with the person watching. Post to each place as unlisted or
private first where the place allows it, and write what you find in `agent/hurdles.md`.
What to expect at each place is in [Posting to places](publishing.md).

## Make it yours

- **A slide with its own artwork each week:** name `slide-designed` in the `slide` step
  in place of `slide-plain`. It needs an agent that can make pictures, and a design
  agreed with the church first.
- **No agent for the thinking steps:** set `answered_by = "gemini"` in
  `config/read-transcript.toml` and `config/write-posts.toml`, and `go` does them too
  ([Settings](settings.md)).
- **The recording is the whole service:** add the steps that find and cut out the
  sermon. Set `whole_service = true` on the `read` step, so that it finds where the
  sermon begins and ends, and add a step with the tool `cut-recording` after it and
  before levelling. [A sermon video out of the live stream](from-a-live-stream.md) shows
  both steps; they work the same on a recording that was handed over.
- **A podcast host that takes video,** as Spotify does: `send = "video"` in
  `config/post-podcast.toml`. Spotify refuses a video whose key frames are 15 seconds or
  more apart; `make-video` puts one every 10 seconds (its setting `keyframe_seconds`).
- **Places whose posts should differ:** `per_place` in `config/write-posts.toml` gives
  one place its own voice, its own title pattern, or both.
- **Something the kit has no tool for,** such as filing the recording in the church's
  archive afterwards: [Make your own](custom.md).
- **No pause,** once the church trusts the result: delete the `approve` step and take it
  out of each `after`. Or move it, so that only the posts wait for a yes.
- **Anything else:** [Your own flow](your-own-flow.md).
