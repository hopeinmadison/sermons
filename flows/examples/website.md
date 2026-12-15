<!-- Written by `uv run kit flows write` from website.toml. Do not edit this page: change the .toml and run that again. -->

# Website from what is already posted

The church already posts each sermon to a podcast (or to YouTube). Every sermon there gets a transcript, a summary and topics, and a page on the website. Nothing about how the church posts has to change.

**What starts it:** Whenever a new sermon has been posted, run `uv run kit go --start`. It finds new sermons and does every step that code can do. `uv run kit next` then says what is left, and for whom.

```mermaid
flowchart TD
  import["Import from a podcast feed"]:::code
  fetch["Fetch the recording"]:::code
  transcribe["Transcribe with Whisper"]:::code
  read["Read the transcript"]:::agent
  publish["Push to GitHub"]:::code
  import --> fetch
  fetch --> transcribe
  transcribe --> read
  read --> publish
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

For a church that posts to YouTube, name the tool `import-youtube` here instead.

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

### 5. Push to GitHub

- **Tool:** `push-to-github`. Commits what has changed in the church's folder (the sermon data, flows, settings, branding, the agent's notes and the church's own tools) and pushes it to the church's repository with git. GitHub then rebuilds the website.
- **Who:** code runs it.
- **Needs:** nothing (and uses, when there: title).
- **Comes after:** Read the transcript.

Leave this step out if someone commits and pushes the church's folder by hand.
