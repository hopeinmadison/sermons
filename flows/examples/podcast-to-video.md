<!-- Written by `uv run kit flows write` from podcast-to-video.toml. Do not edit this page: change the .toml and run that again. -->

# A podcast that posts video too

The church already has an audio podcast. Each episode gets a slide, becomes a video with subtitles, and is posted to YouTube as well. The podcast carries on as it is.

**What starts it:** Whenever a new episode is out, run `uv run kit go --start`. It finds the episode and does every step that code can do. `uv run kit next` then says what is left, and for whom.

```mermaid
flowchart TD
  import["Import from a podcast feed"]:::code
  fetch["Fetch the recording"]:::code
  transcribe["Transcribe with Whisper"]:::code
  read["Read the transcript"]:::agent
  slide["Make a plain slide"]:::code
  video["Make a video from the audio and the picture"]:::code
  subtitles["Make subtitles from the transcript"]:::code
  posts["Write the posts"]:::agent
  post["Post to YouTube"]:::agent
  publish["Push to GitHub"]:::code
  import --> fetch
  fetch --> transcribe
  transcribe --> read
  read --> slide
  fetch --> video
  slide --> video
  transcribe --> subtitles
  read --> posts
  video --> post
  subtitles --> post
  posts --> post
  post --> publish
  classDef code fill:#dbeafe,stroke:#2563eb,color:#0f172a
  classDef agent fill:#fef3c7,stroke:#d97706,color:#0f172a
  classDef person fill:#d1fae5,stroke:#059669,color:#0f172a
```

Blue steps are done by code. Yellow steps are done by the agent. Green steps wait for a person.

## The steps

### 1. Import from a podcast feed

- **Tool:** `import-podcast`. Reads the church's podcast feed and begins a record for each episode: its title, date, speaker and passage (read from the episode's description), its picture, and where it plays.
- **Who:** code runs it.
- **Needs:** nothing.
- **Gives:** title, date, places.
- **Gives when it is there to be found:** speaker, passage, description, length, published, picture.

This brings in every episode in the feed. To make videos only for episodes posted from a certain day on, set `since` in config/import-podcast.toml before the first run.

### 2. Fetch the recording

- **Tool:** `fetch-recording`. Downloads a sermon's recording from a place it is already posted (a podcast's audio file, or a YouTube video) into the working folder, so other steps can work on it.
- **Who:** code runs it.
- **Needs:** somewhere to play it.
- **Gives:** recording.
- **Comes after:** Import from a podcast feed.

### 3. Transcribe with Whisper

- **Tool:** `transcribe`. Turns the recording into a transcript of timed sentences, with the Whisper speech-to-text model running on this machine. Uses a graphics card when there is one, and the processor otherwise.
- **Who:** code runs it.
- **Needs:** recording (and uses, when there: title, speaker, passage).
- **Gives:** transcript.
- **Comes after:** Fetch the recording.

### 4. Read the transcript

- **Tool:** `read-transcript`. Reads the sermon's transcript and writes a short summary, tags it with topics from the church's list, marks the stretches that teach on a topic, names the passage it is preached from, and tidies the title. For a recording of a whole service it also finds where the sermon starts and stops. Everything comes from the transcript; nothing is guessed.
- **Who:** the agent does it, following the tool's description.
- **Needs:** transcript (and uses, when there: title, speaker, passage, length, picture).
- **Gives:** summary.
- **Gives when it is there to be found:** topics, sections, passage, topical, title, where the sermon is.
- **Comes after:** Transcribe with Whisper.

### 5. Make a plain slide

- **Tool:** `slide-plain`. Draws the sermon's picture from its details: the title large, with the passage, the speaker and the date, on the church's colour or on a background picture of the church's. The same layout every week, with no one's judgement in it.
- **Who:** code runs it.
- **Needs:** title (and uses, when there: passage, speaker, date).
- **Gives:** picture.
- **Comes after:** Read the transcript.

The slide comes after the reading so that it shows the tidied title and the exact passage.

### 6. Make a video from the audio and the picture

- **Tool:** `make-video`. Makes a video that shows the sermon's picture for the length of its audio, for places that only take video. The audio recording is kept as it is. A recording that is already a video becomes the sermon's video as it stands.
- **Who:** code runs it.
- **Needs:** recording, picture.
- **Gives:** video.
- **Comes after:** Fetch the recording, Make a plain slide.

### 7. Make subtitles from the transcript

- **Tool:** `make-subtitles`. Writes a subtitle file from the transcript's timed sentences, with long sentences split into captions short enough to read.
- **Who:** code runs it.
- **Needs:** transcript.
- **Gives:** subtitles.
- **Comes after:** Transcribe with Whisper.

### 8. Write the posts

- **Tool:** `write-posts`. Writes the title and the words to post with the sermon in each place the church posts to, from the sermon's summary and details. The words are kept with the sermon, under each place.
- **Who:** the agent does it, following the tool's description.
- **Needs:** title (and uses, when there: summary, transcript, speaker, passage, sections).
- **Gives:** wording.
- **Set for this step:** `places` = `['youtube']`.
- **Comes after:** Read the transcript.

### 9. Post to YouTube

- **Tool:** `post-youtube`. The agent puts the video up on YouTube with the title and words written for it, in the way this church posts there, and brings back the link. The kit does not hold the account: the agent uses the connection or the tool the church gave it.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date).
- **Gives:** places.
- **Comes after:** Make a video from the audio and the picture, Make subtitles from the transcript, Write the posts.

### 10. Push to GitHub

- **Tool:** `push-to-github`. Commits what has changed in the church's folder (the sermon data, flows, settings, branding, the agent's notes and the church's own tools) and pushes it to the church's repository with git. GitHub then rebuilds the website.
- **Who:** code runs it.
- **Needs:** nothing (and uses, when there: title).
- **Comes after:** Post to YouTube.
