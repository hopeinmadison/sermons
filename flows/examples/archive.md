<!-- Written by `uv run kit flows write` from archive.toml. Do not edit this page: change the .toml and run that again. -->

# Years of old recordings, put online

A folder of old recordings on a disk. Each one becomes a sermon with a transcript, a summary and topics, is levelled, gets a slide and a video, and is posted, so the website can play it.

**What starts it:** Run `uv run kit start archive --folder PATH --limit 10` to take in the ten oldest recordings (leave out --limit for all of them). Then `uv run kit go` does every step code can do. Work through a large archive a batch at a time.

```mermaid
flowchart TD
  import["Import a folder of old recordings"]:::code
  level["Level the audio"]:::code
  transcribe["Transcribe with Whisper"]:::code
  read["Read the transcript"]:::agent
  slide["Make a plain slide"]:::code
  video["Make a video from the audio and the picture"]:::code
  posts["Write the posts"]:::agent
  post["Post to YouTube"]:::agent
  publish["Push to GitHub"]:::code
  import --> level
  import --> transcribe
  transcribe --> read
  read --> slide
  level --> video
  slide --> video
  read --> posts
  video --> post
  posts --> post
  post --> publish
  classDef code fill:#dbeafe,stroke:#2563eb,color:#0f172a
  classDef agent fill:#fef3c7,stroke:#d97706,color:#0f172a
  classDef person fill:#d1fae5,stroke:#059669,color:#0f172a
```

Blue steps are done by code. Yellow steps are done by the agent. Green steps wait for a person.

## The steps

### 1. Import a folder of old recordings

- **Tool:** `import-archive`. Begins a record for each recording in a folder, reading the date, the title, and the speaker and passage where they are there, from each file's name. A file whose name holds no date is listed and left alone.
- **Who:** code runs it.
- **Needs:** nothing.
- **Gives:** recording, date, title.
- **Gives when it is there to be found:** speaker, passage.

### 2. Level the audio

- **Tool:** `level-audio`. Brings the recording's loudness to a steady, standard level, so quiet and loud sermons play alike. Measures first, then corrects in a second pass. A video keeps its picture untouched.
- **Who:** code runs it.
- **Needs:** recording.
- **Gives:** loudness.
- **Changes:** recording.
- **Comes after:** Import a folder of old recordings.

### 3. Transcribe with Whisper

- **Tool:** `transcribe`. Turns the recording into a transcript of timed sentences, with the Whisper speech-to-text model running on this machine. Uses a graphics card when there is one, and the processor otherwise.
- **Who:** code runs it.
- **Needs:** recording (and uses, when there: title, speaker, passage).
- **Gives:** transcript.
- **Comes after:** Import a folder of old recordings.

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

### 6. Make a video from the audio and the picture

- **Tool:** `make-video`. Makes a video that shows the sermon's picture for the length of its audio, for places that only take video. The audio recording is kept as it is. A recording that is already a video becomes the sermon's video as it stands.
- **Who:** code runs it.
- **Needs:** recording, picture.
- **Gives:** video.
- **Comes after:** Level the audio, Make a plain slide.

### 7. Write the posts

- **Tool:** `write-posts`. Writes the title and the words to post with the sermon in each place the church posts to, from the sermon's summary and details. The words are kept with the sermon, under each place.
- **Who:** the agent does it, following the tool's description.
- **Needs:** title (and uses, when there: summary, transcript, speaker, passage, sections).
- **Gives:** wording.
- **Set for this step:** `places` = `['youtube']`.
- **Comes after:** Read the transcript.

### 8. Post to YouTube

- **Tool:** `post-youtube`. The agent puts the video up on YouTube with the title and words written for it, in the way this church posts there, and brings back the link. The kit does not hold the account: the agent uses the connection or the tool the church gave it.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date).
- **Gives:** places.
- **Comes after:** Make a video from the audio and the picture, Write the posts.

A sermon needs somewhere to play before the website can show it. To post old recordings to a podcast instead, name `post-podcast` here and write for the place "podcast" in the step before.

### 9. Push to GitHub

- **Tool:** `push-to-github`. Commits what has changed in the church's folder (the sermon data, flows, settings, branding, the agent's notes and the church's own tools) and pushes it to the church's repository with git. GitHub then rebuilds the website.
- **Who:** code runs it.
- **Needs:** nothing (and uses, when there: title).
- **Comes after:** Post to YouTube.
