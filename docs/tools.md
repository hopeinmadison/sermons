<!-- Written by `uv run kit reference` from each tool's tool.toml. Do not edit this page: change the tool and run that again. -->

# The tools

A tool does one [task](tasks.md). Every tool has a name of its own, and a flow's step names the exact tool that does it. Each tool says what it does, where it works best, what it costs, whether it has been tested, the settings it has, and the set-up it needs before it can run. `uv run kit tools` lists them with whether each is set up here, and `uv run kit tool NAME` shows one with the settings in force.

A tool's settings have defaults. A church changes one by writing it in `config/<tool>.toml`, and a flow's step can change it again for that step alone with `with = { ... }`. Files a tool needs from the church (a logo, a font, a design) go in `resources/<tool>/`. [Settings](settings.md) explains all three.

A church can add tools of its own in `tools/`, beside these: [your own tool](contributing.md).

| Tool | Does | Who does it | Tested |
| --- | --- | --- | --- |
| [cut-recording](#cut-recording) | Cut the recording to the sermon | code | yes |
| [fetch-recording](#fetch-recording) | Fetch the recording | code | yes |
| [grab-frame](#grab-frame) | Grab a frame from the video | code | yes |
| [hide-stream](#hide-stream) | Hide the live stream | the agent | no |
| [import-archive](#import-archive) | Import a folder of old recordings | code | yes |
| [import-podcast](#import-podcast) | Import from a podcast feed | code | yes |
| [import-youtube](#import-youtube) | Import from a YouTube playlist | code | yes |
| [level-audio](#level-audio) | Level the audio | code | yes |
| [make-subtitles](#make-subtitles) | Make subtitles from the transcript | code | yes |
| [make-video](#make-video) | Make a video from the audio and the picture | code | yes |
| [post-facebook](#post-facebook) | Post to Facebook | the agent | no |
| [post-podcast](#post-podcast) | Post to the podcast | the agent | no |
| [post-youtube](#post-youtube) | Post to YouTube | the agent | no |
| [push-to-github](#push-to-github) | Push to GitHub | code | yes |
| [read-picture](#read-picture) | Read the sermon's details from its picture | the agent | yes |
| [read-transcript](#read-transcript) | Read the transcript | the agent | yes |
| [sermon-index](#sermon-index) | Sermon Indexer: the website | code | yes |
| [slide-designed](#slide-designed) | Make a designed slide | the agent | no |
| [slide-plain](#slide-plain) | Make a plain slide | code | yes |
| [take-in](#take-in) | Take in a recording | a person | yes |
| [transcribe](#transcribe) | Transcribe with Whisper | code | yes |
| [write-posts](#write-posts) | Write the posts | the agent | yes |

## Tools that are code

They run with no agent and no person: `uv run kit go` runs them.

### <a id="cut-recording"></a>Cut the recording to the sermon

`cut-recording`. Trims a recording of a whole service down to the sermon, using the start and stop that were found in the transcript. The transcript and the topic sections are moved to match, so nothing has to be transcribed again, and each place that still holds the whole service is given the offset that keeps the website's times right there.

- **Task:** [Cut the recording](tasks.md#cut-the-recording).
- **Works best for:** A church that records or streams whole services and wants the sermon by itself.
- **Cost:** Free. A video is encoded again, which takes a few minutes to half an hour for an hour of video, depending on the machine.
- **Tested:** Yes: in tests/, on a short video and a short audio file made for the test. Not yet on a real service.

Settings (the church's go in `config/cut-recording.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `lead_in` | Seconds to keep before the sermon's start. | `0.0` |
| `lead_out` | Seconds to keep after the sermon's end. | `0.0` |
| `copy` | Cut without encoding again. Much faster, but a video then starts at the nearest key frame before the sermon, which can be several seconds early. | `false` |

Set-up:

- ffmpeg is installed. Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

### <a id="fetch-recording"></a>Fetch the recording

`fetch-recording`. Downloads a sermon's recording from a place it is already posted (a podcast's audio file, or a YouTube video) into the working folder, so other steps can work on it.

- **Task:** [Fetch the recording](tasks.md#fetch-the-recording).
- **Works best for:** A church whose sermons are already posted somewhere. Podcast audio downloads anywhere. YouTube needs a home or office connection: it refuses downloads from GitHub and other hosted servers.
- **Cost:** Free. Downloads one file: tens of megabytes for audio, up to a few gigabytes for a long video.
- **Tested:** Yes: a real podcast episode and two real YouTube recordings, on a home connection.

Settings (the church's go in `config/fetch-recording.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `want` | What to fetch from a place that has both: "audio" (smaller, enough for a transcript) or "video" (needed to cut a sermon's video out of a stream). | `"audio"` |
| `place` | The place to fetch from, by the name it has in the record. Leave empty for the first place that plays. | `""` |
| `height` | For video, the tallest picture to fetch, in lines. | `1080` |

### <a id="grab-frame"></a>Grab a frame from the video

`grab-frame`. Saves one frame of the sermon's video as its picture. Useful when the video opens on a slide that shows the title, speaker and passage, for a step that reads them.

- **Task:** [Grab a frame](tasks.md#grab-a-frame).
- **Works best for:** A church whose video shows a title slide at a known moment.
- **Cost:** Free. Takes a second.
- **Tested:** Yes: in tests/, on a short video made for the test. Not yet on a real service.

Settings (the church's go in `config/grab-frame.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `at` | How far into the video the frame is, in seconds. | `3.0` |

Set-up:

- ffmpeg is installed. Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

### <a id="import-archive"></a>Import a folder of old recordings

`import-archive`. Begins a record for each recording in a folder, reading the date, the title, and the speaker and passage where they are there, from each file's name. A file whose name holds no date is listed and left alone.

- **Task:** [Import an archive](tasks.md#import-an-archive).
- **Works best for:** Years of recordings on a disk, named in a regular way. Run it on the machine that holds them.
- **Cost:** Free. The recordings are linked into the working folder, not copied, where the disk allows it.
- **Tested:** Yes: in tests/, on a folder of files made for the test. Not yet on a church's real archive.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--folder` (required): The folder that holds the recordings. Folders inside it are read too.
- `--limit`: Take in at most this many new recordings, the oldest first.

Settings (the church's go in `config/import-archive.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `name_pattern` | How the files are named, without the ending: the words {date}, {title}, {speaker} and {passage} with whatever is written between them. "{date} - {title}" reads "2019-04-21 - He Is Risen.mp3". Files that do not fit are still taken in if their name holds a date written year first. | `"{date} - {title}"` |
| `date_format` | How a date is written in the names, in Python's strptime letters. "%Y-%m-%d" is 2019-04-21, "%m-%d-%y" is 04-21-19, "%B %d, %Y" is April 21, 2019. | `"%Y-%m-%d"` |
| `speaker` | Who preached, for a file whose name names no one. Leave empty for none. | `""` |
| `endings` | The kinds of file that are recordings. | see `uv run kit tool import-archive` |

Set-up:

- ffmpeg is installed (it tells the kit what kind of file each recording is). Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

### <a id="import-podcast"></a>Import from a podcast feed

`import-podcast`. Reads the church's podcast feed and begins a record for each episode: its title, date, speaker and passage (read from the episode's description), its picture, and where it plays.

- **Task:** [Import what is already posted](tasks.md#import-what-is-already-posted).
- **Works best for:** A church that already posts each sermon to a podcast. Runs anywhere, GitHub included.
- **Cost:** Free. One request to the feed each run.
- **Tested:** Yes: against a saved feed in tests/, and against a church's live feed.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--limit`: Add at most this many new sermons, the newest first. A way to start with part of a large back catalogue.
- `--feed_file`: Read the feed from a file on this machine instead of the address.

Settings (the church's go in `config/import-podcast.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `feed` | The podcast feed's address. | none: the church gives it |
| `place` | The name this place has in a sermon's record. | `"podcast"` |
| `speaker` | Who preached, for an episode whose description names no one. For a church with one regular preacher. Leave empty for none. | `""` |
| `since` | Leave out anything posted before this day, written like "2026-12-01". For a church that wants this done only for what it posts from now on. Leave empty to bring in everything that is there. | `""` |

### <a id="import-youtube"></a>Import from a YouTube playlist

`import-youtube`. Reads a YouTube playlist and begins a record for each video: its title, date, the passage named in its title or description, its thumbnail, and where it plays. Private, deleted, upcoming and live videos are left for a later run.

- **Task:** [Import what is already posted](tasks.md#import-what-is-already-posted).
- **Works best for:** A church that already posts each sermon, or streams each service, to YouTube. Needs a home or office connection: YouTube refuses requests for a video's details from GitHub and other hosted servers.
- **Cost:** Free. One request for the playlist, then one for each new video, two seconds apart.
- **Tested:** Yes: the reading of video details in tests/, and against a church's live playlist.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--limit`: Look up at most this many new videos, in playlist order.

Settings (the church's go in `config/import-youtube.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `playlist` | The playlist's address, or its id. | none: the church gives it |
| `place` | The name this place has in a sermon's record. | `"youtube"` |
| `speaker` | Who preached, for a video whose description names no one. For a church with one regular preacher. Leave empty for none. | `""` |
| `pause` | Seconds to wait between requests for videos, so YouTube does not refuse them. | `2.0` |
| `since` | Leave out anything posted before this day, written like "2026-12-01". For a church that wants this done only for what it posts from now on. Leave empty to bring in everything that is there. | `""` |

Set-up:

- The program that reads YouTube (yt-dlp) is installed. Run `uv sync --extra youtube` in the church's folder.

### <a id="level-audio"></a>Level the audio

`level-audio`. Brings the recording's loudness to a steady, standard level, so quiet and loud sermons play alike. Measures first, then corrects in a second pass. A video keeps its picture untouched.

- **Task:** [Level the audio](tasks.md#level-the-audio).
- **Works best for:** Any recording that was not already mastered. Do it before making a video or posting.
- **Cost:** Free. A few minutes for an hour of sound.
- **Tested:** Yes: on a real sermon's audio, and in tests/ on a short video.

Settings (the church's go in `config/level-audio.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `target` | The loudness to bring it to, in LUFS. -16 is the usual level for speech and podcasts; YouTube plays at about -14. | `-16.0` |
| `peak` | The loudest peak allowed, in dBTP. | `-1.5` |
| `range` | How much the loudness may vary within the recording, in LU. | `11.0` |
| `bitrate` | The quality the sound is saved at. | `"160k"` |

Set-up:

- ffmpeg is installed. Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

### <a id="make-subtitles"></a>Make subtitles from the transcript

`make-subtitles`. Writes a subtitle file from the transcript's timed sentences, with long sentences split into captions short enough to read.

- **Task:** [Make subtitles](tasks.md#make-subtitles).
- **Works best for:** Any sermon with a transcript that is going to a place that shows captions, such as YouTube or Facebook.
- **Cost:** Free. Instant.
- **Tested:** Yes: in tests/, and on a real transcript.

Settings (the church's go in `config/make-subtitles.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `format` | The kind of subtitle file: "srt" (taken by nearly every place) or "vtt" (for web players). | `"srt"` |
| `line_length` | The most characters on one line of a caption. | `42` |
| `lines` | The most lines in one caption. | `2` |

### <a id="make-video"></a>Make a video from the audio and the picture

`make-video`. Makes a video that shows the sermon's picture for the length of its audio, for places that only take video. The audio recording is kept as it is. A recording that is already a video becomes the sermon's video as it stands.

- **Task:** [Make a video](tasks.md#make-a-video).
- **Works best for:** A church that records audio only and wants its sermons on YouTube or Facebook as well.
- **Cost:** Free. About four minutes for an hour of audio on a laptop.
- **Tested:** Yes: with a real sermon's audio and a slide, and in tests/.

Settings (the church's go in `config/make-video.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `width` | The video's width in pixels. | `1920` |
| `height` | The video's height in pixels. | `1080` |
| `rate` | Frames a second. The picture does not move, so this only matters to places that refuse unusual rates. | `30` |

Set-up:

- ffmpeg is installed. Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).

### <a id="push-to-github"></a>Push to GitHub

`push-to-github`. Commits what has changed in the church's folder (the sermon data, flows, settings, branding, the agent's notes and the church's own tools) and pushes it to the church's repository with git. GitHub then rebuilds the website.

- **Task:** [Publish the data](tasks.md#publish-the-data).
- **Works best for:** Any machine where `git push` already works for the church's repository: a person's computer, or an agent that was given a way to push.
- **Cost:** Free.
- **Tested:** Yes: in tests/, against a repository on this machine. Not yet against GitHub itself.

Settings (the church's go in `config/push-to-github.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `paths` | The folders and files that are sent. | see `uv run kit tool push-to-github` |
| `message` | The note saved with the change. {title} stands for the sermon's title, or "12 sermons" when several go at once. | `"Sermon data: {title}"` |

Set-up:

- git is installed. Install git from git-scm.com.
- This machine can push to the church's repository. Run `git push` in the church's folder once. If it asks to sign in, follow docs/publishing.md.

### <a id="sermon-index"></a>Sermon Indexer: the website

`sermon-index`. Builds the church's sermon website from its sermon data: a page for every sermon with its player, summary, topics and full transcript, search across every word preached, a Scripture index of every passage preached from or mentioned, and pages by topic and speaker. Recordings are never stored; they play from where the church posted them.

- **Task:** [Build the website](tasks.md#build-the-website).
- **Works best for:** Every church. GitHub builds and serves it for free each time the sermon data changes.
- **Cost:** Free on GitHub Pages.
- **Tested:** Yes: on churches' real data, in tests/ and by eye, and on live sites.

Given when the website is built (`uv run kit build`):

- `--base`: The path the site is served from, such as /sermons/. Leave out for the top of a domain.

Settings (the church's go in `config/sermon-index.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `title` | The website's name, shown in the browser tab and in link previews. | none: the church gives it |
| `url` | The website's full address, such as https://sermons.example.org. | none: the church gives it |
| `player` | For a sermon that can be both listened to and watched, which the page shows first: "audio" or "video". | `"audio"` |
| `switch` | For a sermon that can be both listened to and watched, offer a button that changes to the other. | `true` |
| `listen_label` | The name of where people follow the church's sermons, such as "Spotify" or "YouTube". Shown as "Listen on ..." in the footer and "Open on ..." beside a sermon's audio player. | `""` |
| `listen_url` | The address that goes with listen_label. Leave empty to hide the footer link. | `""` |
| `credit` | Show the line "Created with the Sermon Indexer tool from solafide.dev" in the footer. | `true` |
| `bible` | The Bible shown on the site, and the ones used to spot Scripture read aloud. 'display' names a file in tools/sermon-index/bible/ and must be public domain or licensed for this use (never the ESV); 'display_name', 'display_abbreviation', 'display_url' and 'display_license' credit it; 'match' lists the translations compared with the transcript, which are never shown; 'link' is an optional link to read a passage elsewhere, with 'label', 'url' ({ref} becomes the reference, like "John+3:16") and 'note'. | see `uv run kit tool sermon-index` |

### <a id="slide-plain"></a>Make a plain slide

`slide-plain`. Draws the sermon's picture from its details: the title large, with the passage, the speaker and the date, on the church's colour or on a background picture of the church's. The same layout every week, with no one's judgement in it.

- **Task:** [Make a slide](tasks.md#make-a-slide).
- **Works best for:** A church that wants a clean, consistent picture for every sermon with nothing to set up. For slides with their own artwork each week, use slide-designed.
- **Cost:** Free. Instant.
- **Tested:** Yes: in tests/, and with a real sermon's details.

Settings (the church's go in `config/slide-plain.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `background` | The background colour, such as "#0a0a0b". Leave empty to use the band colour from [branding.colors] in church.toml. | `""` |
| `background_picture` | A picture to draw behind the words, as a file name in resources/slide-plain/. It is darkened so the words stay readable. Leave empty for a plain colour. | `""` |
| `darken` | How much a background picture is darkened, from 0 (not at all) to 1 (black). | `0.55` |
| `text` | The colour of the words. | `"#ffffff"` |
| `accent` | The colour of the line under the title and of the passage. Leave empty to use the accent colour from [branding.colors] in church.toml. | `""` |
| `show` | What is written under the title, in this order. Any of "passage", "speaker", "date". | `["passage", "speaker", "date"]` |
| `font` | A font file (.ttf or .otf) for the words, as a file name in resources/slide-plain/. Leave empty for the built-in font. | `""` |
| `font_bold` | A font file for the title, as a file name in resources/slide-plain/. Leave empty to use 'font'. | `""` |
| `logo` | A logo to put in the corner, as a file name in resources/slide-plain/ (a PNG with a clear background works best). Leave empty for none. | `""` |
| `width` | The slide's width in pixels. | `1920` |
| `height` | The slide's height in pixels. | `1080` |

### <a id="transcribe"></a>Transcribe with Whisper

`transcribe`. Turns the recording into a transcript of timed sentences, with the Whisper speech-to-text model running on this machine. Uses a graphics card when there is one, and the processor otherwise.

- **Task:** [Transcribe](tasks.md#transcribe).
- **Works best for:** Any machine with a few gigabytes of memory. With a graphics card an hour of preaching takes about a minute; on a processor alone, from a quarter of the recording's length on a recent laptop to all of it on a small hosted machine.
- **Cost:** Free. The first run downloads the model (about 1.6 GB for the default).
- **Tested:** Yes: on real sermons, on a graphics card and on a processor.

Settings (the church's go in `config/transcribe.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `model` | The Whisper model. | `"large-v3-turbo"` |
| `hint` | Extra words the model should expect, such as preachers' names and words the church uses. The church's name and place, and the sermon's title, speaker and passage when they are known, are always included. | `""` |
| `language` | The language spoken, as a two-letter code. | `"en"` |
| `device` | Where the model runs: "auto" uses a graphics card when there is one. | `"auto"` |
| `batch_size` | How many stretches of sound are worked on at once. 0 lets the tool choose: 8 on a graphics card, 4 on a processor. | `0` |

Set-up:

- The Whisper program (faster-whisper) is installed. Run `uv sync --extra transcribe` in the church's folder. Add `--extra gpu` on a machine with an NVIDIA graphics card.

## Tools the agent does

The kit writes the job (what to do, with what, and what to hand back), the agent does it and writes its answer, and the kit checks the answer against the task's contract before anything is saved.

### <a id="hide-stream"></a>Hide the live stream

`hide-stream`. Once the sermon is up by itself, the agent hides the live stream it was cut from, in the way this church has chosen, so people find the sermon and not the whole service. The record then notes that the stream is hidden, and the website stops playing from it.

- **Task:** [Retire a posting](tasks.md#retire-a-posting).
- **Works best for:** A church that streams its service live and then posts the sermon cut out of it.
- **Cost:** The agent's own effort.
- **Tested:** No. It needs the church's own account, so it can only be tried in a church's set-up.

Settings (the church's go in `config/hide-stream.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `place` | The name the live stream has in a sermon's record. | `"stream"` |
| `action` | What is done to the stream: "unlist" (still reachable by its link), "private" (only the church can see it) or "delete". | `"unlist"` |
| `how` | How this church's agent changes a video on the stream's site, written out when it was set up: which connection or tool is used, and on which account. | none: the church gives it |

Set-up:

- The church has said that its live streams may be hidden once the sermon is posted. Ask the church. Some churches keep the whole service up on purpose.

### <a id="post-facebook"></a>Post to Facebook

`post-facebook`. The agent puts the video up on Facebook with the title and words written for it, in the way this church posts there, and brings back the link. The kit does not hold the account: the agent uses the connection or the tool the church gave it.

- **Task:** [Post to a place](tasks.md#post-to-a-place).
- **Works best for:** A church whose agent has been given a way to post to Facebook: a connector, or a small tool of the church's own in tools/.
- **Cost:** The agent's own effort. Facebook is free to post to.
- **Tested:** No. It needs the church's own account, so it can only be tried in a church's set-up.

Settings (the church's go in `config/post-facebook.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `place` | The name this place has in a sermon's record. | `"facebook"` |
| `how` | How this church posts to Facebook, written out step by step when it was set up: which connection or tool is used, which account or page, and anything that must be chosen on the way. | none: the church gives it |

Set-up:

- The agent has posted to Facebook once as a trial, and the church has seen it. Post one sermon as a trial (unlisted or private where the place allows), show the church, and write down in 'how' exactly what was done.

### <a id="post-podcast"></a>Post to the podcast

`post-podcast`. The agent puts the audio up on the podcast with the title and words written for it, in the way this church posts there, and brings back the link. The kit does not hold the account: the agent uses the connection or the tool the church gave it.

- **Task:** [Post to a place](tasks.md#post-to-a-place).
- **Works best for:** A church whose agent has been given a way to post to the podcast: a connector, or a small tool of the church's own in tools/.
- **Cost:** The agent's own effort. Whatever the church already pays its podcast host.
- **Tested:** No. It needs the church's own account, so it can only be tried in a church's set-up.

Settings (the church's go in `config/post-podcast.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `place` | The name this place has in a sermon's record. | `"podcast"` |
| `how` | How this church posts to the podcast, written out step by step when it was set up: which connection or tool is used, which account or page, and anything that must be chosen on the way. | none: the church gives it |

Set-up:

- The agent has posted to the podcast once as a trial, and the church has seen it. Post one sermon as a trial (unlisted or private where the place allows), show the church, and write down in 'how' exactly what was done.

### <a id="post-youtube"></a>Post to YouTube

`post-youtube`. The agent puts the video up on YouTube with the title and words written for it, in the way this church posts there, and brings back the link. The kit does not hold the account: the agent uses the connection or the tool the church gave it.

- **Task:** [Post to a place](tasks.md#post-to-a-place).
- **Works best for:** A church whose agent has been given a way to post to YouTube: a connector, or a small tool of the church's own in tools/.
- **Cost:** The agent's own effort. YouTube is free to post to.
- **Tested:** No. It needs the church's own account, so it can only be tried in a church's set-up.

Settings (the church's go in `config/post-youtube.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `place` | The name this place has in a sermon's record. | `"youtube"` |
| `how` | How this church posts to YouTube, written out step by step when it was set up: which connection or tool is used, which account or page, and anything that must be chosen on the way. | none: the church gives it |
| `visibility` | Who can see the video once it is up: "public", "unlisted" or "private". | `"public"` |
| `playlist` | A playlist to add the video to, by its address. Leave empty for none. | `""` |

Set-up:

- The agent has posted to YouTube once as a trial, and the church has seen it. Post one sermon as a trial (unlisted or private where the place allows), show the church, and write down in 'how' exactly what was done.

### <a id="read-picture"></a>Read the sermon's details from its picture

`read-picture`. Looks at the sermon's picture (a title slide, a thumbnail, a frame of the video) and reads the title, the speaker and the passage that are written on it. What the picture does not show is left empty.

- **Task:** [Read details from a picture](tasks.md#read-details-from-a-picture).
- **Works best for:** A church whose slide or thumbnail shows the sermon's details, when nobody types them in. Needs an agent or a service that can look at pictures.
- **Cost:** The agent's own effort for one picture, or nothing on Gemini's free tier.
- **Tested:** Yes: by an agent answering the job and with Gemini, each on one slide.

Settings (the church's go in `config/read-picture.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `answered_by` | Who answers: "agent" (the agent running the kit, which is also the language model) or a language-model service the kit calls itself ("gemini"). | `"agent"` |
| `model` | With a service, the model to ask. With an agent, a label saved with the answer. | `""` |

### <a id="read-transcript"></a>Read the transcript

`read-transcript`. Reads the sermon's transcript and writes a short summary, tags it with topics from the church's list, marks the stretches that teach on a topic, names the passage it is preached from, and tidies the title. For a recording of a whole service it also finds where the sermon starts and stops. Everything comes from the transcript; nothing is guessed.

- **Task:** [Read the transcript](tasks.md#read-the-transcript).
- **Works best for:** Every sermon with a transcript. The agent running the kit can do it itself, or the kit can ask Gemini, which is free at this size.
- **Cost:** The agent's own effort (about 15,000 words of reading for an hour's sermon), or nothing on Gemini's free tier.
- **Tested:** Yes: by an agent answering the job and with Gemini, on a real sermon. The version before this one read several hundred real sermons with Gemini.

Settings (the church's go in `config/read-transcript.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `answered_by` | Who answers: "agent" (the agent running the kit, which is also the language model) or a language-model service the kit calls itself ("gemini"). | `"agent"` |
| `model` | With a service, the model to ask. With an agent, a label saved with the answer. | `""` |
| `preacher` | How summaries refer to the preacher. It completes the sentence "Refer to the preacher ...". | see `uv run kit tool read-transcript` |
| `title_from` | Where the sermon's title comes from: "details" keeps the title it has, tidied. "picture" reads the title shown in the sermon's picture, for a church whose recordings are all named alike ("Sunday Service - June 14"); when the picture shows none, the title it has is kept. | `"details"` |
| `title_when_missing` | What to do when a sermon arrives with no title: "leave" gives none, and the sermon waits for a person to give one. "write" has the reader write one from the sermon (the preacher's own name for it when they say one). Use "write" only in a flow where someone from the church sees the title before it goes out. | `"leave"` |
| `whole_service` | The recording is a whole service, so find where the sermon itself starts and stops. | `false` |
| `new_topics` | When no topic on the church's list fits, a new one may be added to data/topics.json. | `true` |

### <a id="slide-designed"></a>Make a designed slide

`slide-designed`. The agent makes the sermon's picture itself, following the design language the church has agreed with it: the style, the colours, where the words go, what kind of artwork suits a passage. Examples of slides the church likes are kept in resources/slide-designed/ for it to look at.

- **Task:** [Make a slide](tasks.md#make-a-slide).
- **Works best for:** A church that wants each sermon's picture to have its own artwork in a consistent style, and whose agent can make pictures.
- **Cost:** Whatever the agent's picture-making costs for one picture a sermon.
- **Tested:** No. It needs an agent that can make pictures, and none was at hand when this was written.

Settings (the church's go in `config/slide-designed.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `design` | The church's design language for slides, written out in full with the church: style, colours, fonts, where the title, passage, speaker and date go, what artwork is wanted and what is never wanted. | none: the church gives it |
| `width` | The slide's width in pixels. | `1920` |
| `height` | The slide's height in pixels. | `1080` |

Set-up:

- The church and the agent have talked through how slides should look, and the result is written in 'design'. Ask the church for slides it likes, put them in resources/slide-designed/, agree the design language together, make one or two slides to show, and write what was agreed in config/slide-designed.toml.
- The agent can make pictures, and a slide it made has been shown to the church. Make a slide for a recent sermon and show it. If the agent cannot make pictures, use slide-plain.

### <a id="write-posts"></a>Write the posts

`write-posts`. Writes the title and the words to post with the sermon in each place the church posts to, from the sermon's summary and details. The words are kept with the sermon, under each place.

- **Task:** [Write the posts](tasks.md#write-the-posts).
- **Works best for:** A church that posts sermons to places that each want a title and a description.
- **Cost:** The agent's own effort for a short piece of writing, or nothing on Gemini's free tier.
- **Tested:** Yes: by an agent answering the job and with Gemini, on a real sermon.

Settings (the church's go in `config/write-posts.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `answered_by` | Who answers: "agent" (the agent running the kit, which is also the language model) or a language-model service the kit calls itself ("gemini"). | `"agent"` |
| `model` | With a service, the model to ask. With an agent, a label saved with the answer. | `""` |
| `places` | The places to write for, by the names they have in a sermon's record, such as ["youtube", "facebook"]. | none: the church gives it |
| `voice` | How the church's posts should sound, in a sentence or two. Written with the church. | see `uv run kit tool write-posts` |
| `title` | How a post's title is made up, using {title}, {speaker}, {passage} and {date}. | `"{title} \| {passage}"` |
| `from_transcript` | Give the writer the whole transcript as well as the summary. Better words, for about fifty times the reading. | `false` |

## Tools a person does

Something only a person can hand over.

### <a id="take-in"></a>Take in a recording

`take-in`. Someone hands over a recording, and the kit begins the sermon's record with it. Only the file is needed. The date, title, speaker and passage can be given at the same time, or found later by other steps.

- **Task:** [Take in a recording](tasks.md#take-in-a-recording).
- **Works best for:** A church whose sermon starts as a file: a camera's video, a sound desk's recording, a file dropped in a shared folder.
- **Cost:** Free.
- **Tested:** Yes: in tests/, and with a real recording.

Given when a sermon is begun (`uv run kit start FLOW --name value`):

- `--file` (required): The recording: an audio or video file on this machine.
- `--date`: The day it was preached, such as 2026-03-08.
- `--title`: The sermon's title.
- `--speaker`: Who preached.
- `--passage`: The passage it was preached from, such as "Ephesians 6:10-20".

Settings (the church's go in `config/take-in.toml`):

| Setting | What it is | Default |
| --- | --- | --- |
| `date_when_missing` | What the sermon's date is when none is given and the file's name holds none: "ask" leaves it empty for someone to give, "last-sunday" takes the Sunday on or before the day the file is handed over, "today" takes that day. | `"ask"` |

Set-up:

- ffmpeg is installed (it tells the kit what kind of file it was given). Install ffmpeg from ffmpeg.org, or with the machine's package manager (`winget install ffmpeg`, `brew install ffmpeg`, `apt install ffmpeg`).
