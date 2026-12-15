<!-- Written by `uv run kit flows write` from live-stream.toml. Do not edit this page: change the .toml and run that again. -->

# A clean sermon video out of the live stream

The church streams its whole service to YouTube. The sermon is found in the stream, cut out, levelled, and posted as a video of its own with a slide and subtitles. The stream is then hidden, and the website plays the sermon.

**What starts it:** After each service, run `uv run kit go --start`. It finds the new stream and does every step that code can do, on a home or office connection. `uv run kit next` then says what is left, and for whom.

```mermaid
flowchart TD
  import["Import from a YouTube playlist"]:::code
  fetch["Fetch the recording"]:::code
  transcribe["Transcribe with Whisper"]:::code
  read["Read the transcript"]:::agent
  check_the_cut{{"Pause: Someone looks at where the sermon was found to start and..."}}:::person
  cut["Cut the recording to the sermon"]:::code
  level["Level the audio"]:::code
  slide["Make a plain slide"]:::code
  subtitles["Make subtitles from the transcript"]:::code
  posts["Write the posts"]:::agent
  video["Make a video from the audio and the picture"]:::code
  post["Post to YouTube"]:::agent
  hide["Hide the live stream"]:::agent
  publish["Push to GitHub"]:::code
  import --> fetch
  fetch --> transcribe
  transcribe --> read
  read --> check_the_cut
  check_the_cut --> cut
  cut --> level
  read --> slide
  cut --> subtitles
  read --> posts
  level --> video
  slide --> video
  video --> post
  subtitles --> post
  posts --> post
  post --> hide
  hide --> publish
  classDef code fill:#dbeafe,stroke:#2563eb,color:#0f172a
  classDef agent fill:#fef3c7,stroke:#d97706,color:#0f172a
  classDef person fill:#d1fae5,stroke:#059669,color:#0f172a
```

Blue steps are done by code. Yellow steps are done by the agent. Green steps wait for a person.

## The steps

### 1. Import from a YouTube playlist

- **Tool:** `import-youtube`. Reads a YouTube playlist and begins a record for each video: its title, date, the passage named in its title or description, its thumbnail, and where it plays. Private, deleted, upcoming and live videos are left for a later run.
- **Who:** code runs it.
- **Needs:** nothing.
- **Gives:** title, date, places.
- **Gives when it is there to be found:** speaker, passage, description, length, published, picture.
- **Set for this step:** `place` = `stream`.

Set this tool's playlist to the church's live streams, and set `since` in config/import-youtube.toml to the day to begin from, or every past stream is brought in. The stream is recorded as the place called "stream", so the sermon's own video can be the place called "youtube".

### 2. Fetch the recording

- **Tool:** `fetch-recording`. Downloads a sermon's recording from a place it is already posted (a podcast's audio file, or a YouTube video) into the working folder, so other steps can work on it.
- **Who:** code runs it.
- **Needs:** somewhere to play it.
- **Gives:** recording.
- **Set for this step:** `want` = `video`, `place` = `stream`.
- **Comes after:** Import from a YouTube playlist.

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
- **Set for this step:** `whole_service` = `True`.
- **Comes after:** Transcribe with Whisper.

### 5. Pause: Someone looks at where the sermon was found to start and...

Someone looks at where the sermon was found to start and stop (`uv run kit show SERMON` gives the bounds in seconds) and corrects them if they are off, with `uv run kit set SERMON bounds '{"start": 1680, "end": 4370}'`.

- **Who:** a person. Nothing after this step happens until someone records that it is done.
- **Comes after:** Read the transcript.

### 6. Cut the recording to the sermon

- **Tool:** `cut-recording`. Trims a recording of a whole service down to the sermon, using the start and stop that were found in the transcript. The transcript and the topic sections are moved to match, so nothing has to be transcribed again, and each place that still holds the whole service is given the offset that keeps the website's times right there.
- **Who:** code runs it.
- **Needs:** recording, where the sermon is (and uses, when there: transcript, sections, places).
- **Changes:** recording, transcript, where the sermon is, sections, places.
- **Comes after:** Pause: Someone looks at where the sermon was found to start and....

### 7. Level the audio

- **Tool:** `level-audio`. Brings the recording's loudness to a steady, standard level, so quiet and loud sermons play alike. Measures first, then corrects in a second pass. A video keeps its picture untouched.
- **Who:** code runs it.
- **Needs:** recording.
- **Gives:** loudness.
- **Changes:** recording.
- **Comes after:** Cut the recording to the sermon.

### 8. Make a plain slide

- **Tool:** `slide-plain`. Draws the sermon's picture from its details: the title large, with the passage, the speaker and the date, on the church's colour or on a background picture of the church's. The same layout every week, with no one's judgement in it.
- **Who:** code runs it.
- **Needs:** title (and uses, when there: passage, speaker, date).
- **Gives:** picture.
- **Comes after:** Read the transcript.

### 9. Make subtitles from the transcript

- **Tool:** `make-subtitles`. Writes a subtitle file from the transcript's timed sentences, with long sentences split into captions short enough to read.
- **Who:** code runs it.
- **Needs:** transcript.
- **Gives:** subtitles.
- **Comes after:** Cut the recording to the sermon.

### 10. Write the posts

- **Tool:** `write-posts`. Writes the title and the words to post with the sermon in each place the church posts to, from the sermon's summary and details. The words are kept with the sermon, under each place.
- **Who:** the agent does it, following the tool's description.
- **Needs:** title (and uses, when there: summary, transcript, speaker, passage, sections).
- **Gives:** wording.
- **Set for this step:** `places` = `['youtube']`.
- **Comes after:** Read the transcript.

### 11. Make a video from the audio and the picture

- **Tool:** `make-video`. Makes a video that shows the sermon's picture for the length of its audio, for places that only take video. The audio recording is kept as it is. A recording that is already a video becomes the sermon's video as it stands.
- **Who:** code runs it.
- **Needs:** recording, picture.
- **Gives:** video.
- **Comes after:** Level the audio, Make a plain slide.

The recording is a video already, so this only marks it as the sermon's video. It is here so the same flow works on a week when only audio was captured.

### 12. Post to YouTube

- **Tool:** `post-youtube`. The agent puts the video up on YouTube with the title and words written for it, in the way this church posts there, and brings back the link. The kit does not hold the account: the agent uses the connection or the tool the church gave it.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date).
- **Gives:** places.
- **Comes after:** Make a video from the audio and the picture, Make subtitles from the transcript, Write the posts.

### 13. Hide the live stream

- **Tool:** `hide-stream`. Once the sermon is up by itself, the agent hides the live stream it was cut from, in the way this church has chosen, so people find the sermon and not the whole service. The record then notes that the stream is hidden, and the website stops playing from it.
- **Who:** the agent does it, following the tool's description.
- **Needs:** places.
- **Changes:** places.
- **Comes after:** Post to YouTube.

### 14. Push to GitHub

- **Tool:** `push-to-github`. Commits what has changed in the church's folder (the sermon data, flows, settings, branding, the agent's notes and the church's own tools) and pushes it to the church's repository with git. GitHub then rebuilds the website.
- **Who:** code runs it.
- **Needs:** nothing (and uses, when there: title).
- **Comes after:** Hide the live stream.
