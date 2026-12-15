<!-- Written by `uv run kit flows write` from weekly.toml. Do not edit this page: change the .toml and run that again. -->

# The whole week, from a recording to everywhere

Someone hands over Sunday's recording. It is levelled, transcribed and read; a slide, a video, subtitles and posts are made; the church says yes; and it goes up everywhere the church posts, and onto the website.

**What starts it:** When the recording is ready, run `uv run kit start weekly --file PATH`. Then `uv run kit go` does every step code can do, and `uv run kit next` says what is waiting for the agent or for a person.

```mermaid
flowchart TD
  take_in["Take in a recording"]:::person
  level["Level the audio"]:::code
  transcribe["Transcribe with Whisper"]:::code
  read["Read the transcript"]:::agent
  slide["Make a plain slide"]:::code
  subtitles["Make subtitles from the transcript"]:::code
  video["Make a video from the audio and the picture"]:::code
  posts["Write the posts"]:::agent
  approve{{"Pause: Someone from the church looks at the title, the summary,..."}}:::person
  youtube["Post to YouTube"]:::agent
  podcast["Post to the podcast"]:::agent
  facebook["Post to Facebook"]:::agent
  publish["Push to GitHub"]:::code
  take_in --> level
  take_in --> transcribe
  transcribe --> read
  read --> slide
  transcribe --> subtitles
  level --> video
  slide --> video
  read --> posts
  slide --> approve
  posts --> approve
  approve --> youtube
  video --> youtube
  subtitles --> youtube
  approve --> podcast
  level --> podcast
  approve --> facebook
  video --> facebook
  subtitles --> facebook
  youtube --> publish
  podcast --> publish
  facebook --> publish
  classDef code fill:#dbeafe,stroke:#2563eb,color:#0f172a
  classDef agent fill:#fef3c7,stroke:#d97706,color:#0f172a
  classDef person fill:#d1fae5,stroke:#059669,color:#0f172a
```

Blue steps are done by code. Yellow steps are done by the agent. Green steps wait for a person.

## The steps

### 1. Take in a recording

- **Tool:** `take-in`. Someone hands over a recording, and the kit begins the sermon's record with it. Only the file is needed. The date, title, speaker and passage can be given at the same time, or found later by other steps.
- **Who:** a person hands something over, and the kit files it.
- **Needs:** nothing.
- **Gives:** recording.
- **Gives when it is there to be found:** date, title, speaker, passage.
- **Set for this step:** `date_when_missing` = `last-sunday`.

### 2. Level the audio

- **Tool:** `level-audio`. Brings the recording's loudness to a steady, standard level, so quiet and loud sermons play alike. Measures first, then corrects in a second pass. A video keeps its picture untouched.
- **Who:** code runs it.
- **Needs:** recording.
- **Gives:** loudness.
- **Changes:** recording.
- **Comes after:** Take in a recording.

### 3. Transcribe with Whisper

- **Tool:** `transcribe`. Turns the recording into a transcript of timed sentences, with the Whisper speech-to-text model running on this machine. Uses a graphics card when there is one, and the processor otherwise.
- **Who:** code runs it.
- **Needs:** recording (and uses, when there: title, speaker, passage).
- **Gives:** transcript.
- **Comes after:** Take in a recording.

### 4. Read the transcript

- **Tool:** `read-transcript`. Reads the sermon's transcript and writes a short summary, tags it with topics from the church's list, marks the stretches that teach on a topic, names the passage it is preached from, and tidies the title. For a recording of a whole service it also finds where the sermon starts and stops. Everything comes from the transcript; nothing is guessed.
- **Who:** the agent does it, following the tool's description.
- **Needs:** transcript (and uses, when there: title, speaker, passage, length, picture).
- **Gives:** summary.
- **Gives when it is there to be found:** topics, sections, passage, topical, title, where the sermon is.
- **Set for this step:** `title_when_missing` = `write`.
- **Comes after:** Transcribe with Whisper.

When nobody gave a title with the recording, the reader writes one here, and the church sees it at the pause before anything goes out. To change it: `uv run kit set SERMON title "..."`.

### 5. Make a plain slide

- **Tool:** `slide-plain`. Draws the sermon's picture from its details: the title large, with the passage, the speaker and the date, on the church's colour or on a background picture of the church's. The same layout every week, with no one's judgement in it.
- **Who:** code runs it.
- **Needs:** title (and uses, when there: passage, speaker, date).
- **Gives:** picture.
- **Comes after:** Read the transcript.

### 6. Make subtitles from the transcript

- **Tool:** `make-subtitles`. Writes a subtitle file from the transcript's timed sentences, with long sentences split into captions short enough to read.
- **Who:** code runs it.
- **Needs:** transcript.
- **Gives:** subtitles.
- **Comes after:** Transcribe with Whisper.

### 7. Make a video from the audio and the picture

- **Tool:** `make-video`. Makes a video that shows the sermon's picture for the length of its audio, for places that only take video. The audio recording is kept as it is. A recording that is already a video becomes the sermon's video as it stands.
- **Who:** code runs it.
- **Needs:** recording, picture.
- **Gives:** video.
- **Comes after:** Level the audio, Make a plain slide.

### 8. Write the posts

- **Tool:** `write-posts`. Writes the title and the words to post with the sermon in each place the church posts to, from the sermon's summary and details. The words are kept with the sermon, under each place.
- **Who:** the agent does it, following the tool's description.
- **Needs:** title (and uses, when there: summary, transcript, speaker, passage, sections).
- **Gives:** wording.
- **Set for this step:** `places` = `['youtube', 'podcast', 'facebook']`.
- **Comes after:** Read the transcript.

### 9. Pause: Someone from the church looks at the title, the summary,...

Someone from the church looks at the title, the summary, the slide and the posts, and says they can go out.

- **Who:** a person. Nothing after this step happens until someone records that it is done.
- **Comes after:** Make a plain slide, Write the posts.

### 10. Post to YouTube

- **Tool:** `post-youtube`. The agent puts the video up on YouTube with the title and words written for it, in the way this church posts there, and brings back the link. The kit does not hold the account: the agent uses the connection or the tool the church gave it.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date).
- **Gives:** places.
- **Comes after:** Pause: Someone from the church looks at the title, the summary,..., Make a video from the audio and the picture, Make subtitles from the transcript.

### 11. Post to the podcast

- **Tool:** `post-podcast`. The agent puts the sermon up on the podcast with the title and words written for it, in the way this church posts there, and brings back the link. The kit does not hold the account: the agent uses the connection or the tool the church gave it.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date).
- **Gives:** places.
- **Comes after:** Pause: Someone from the church looks at the title, the summary,..., Level the audio.

### 12. Post to Facebook

- **Tool:** `post-facebook`. The agent puts the video up on Facebook with the title and words written for it, in the way this church posts there, and brings back the link. The kit does not hold the account: the agent uses the connection or the tool the church gave it.
- **Who:** the agent does it, following the tool's description.
- **Needs:** recording, wording (and uses, when there: video, picture, subtitles, title, date).
- **Gives:** places.
- **Comes after:** Pause: Someone from the church looks at the title, the summary,..., Make a video from the audio and the picture, Make subtitles from the transcript.

### 13. Push to GitHub

- **Tool:** `push-to-github`. Commits what has changed in the church's folder (the sermon data, flows, settings, branding, the agent's notes and the church's own tools) and pushes it to the church's repository with git. GitHub then rebuilds the website.
- **Who:** code runs it.
- **Needs:** nothing (and uses, when there: title).
- **Comes after:** Post to YouTube, Post to the podcast, Post to Facebook.
