<!-- Written by `uv run kit reference` from contracts/. Do not edit this page: change the contracts and run that again. -->

# Pieces and tasks

Everything the kit knows about a sermon is a **piece**: its title, its transcript, its picture, where it is posted. Each piece has one fixed shape. A **task** is one job done on a sermon, and its **contract** says which pieces it needs before it can run, which it uses when the sermon has them, and which it hands back. A **tool** does a task ([the tools](tools.md)), and a **flow** puts tools in order ([flows](flows.md)).

Three rules hold for every task:

- **It never guesses.** A piece it cannot find comes back empty, and the sermon waits for another tool or a person.
- **What it hands back is checked** against the piece's shape before it is saved. An answer that does not fit is refused, with the reason.
- **A person's word stands.** A piece a person gave is not replaced by a tool's, unless changing that piece is the task's whole purpose (a levelled recording).

This page is written from the files in `contracts/`. `uv run kit pieces` and `uv run kit tasks` print the same lists.

## The pieces of sermon data

| Piece | Its name | What it is | Where it is kept |
| --- | --- | --- | --- |
| <a id="bounds"></a>Where the sermon is | `bounds` | Where the sermon starts and stops inside a longer recording, in seconds of the transcript. | In the sermon's record. |
| <a id="date"></a>Date | `date` | The day the sermon was preached, in the church's time zone. | In the sermon's record. |
| <a id="description"></a>Description | `description` | The church's own words about the sermon, as it was posted. | In the sermon's record. |
| <a id="duration"></a>Length | `duration` | How long the sermon runs, in seconds. | In the sermon's record. |
| <a id="loudness"></a>Loudness | `loudness` | The measured loudness of the recording, in LUFS. | In the sermon's record. |
| <a id="passage"></a>Passage | `passage` | The Scripture passage the sermon is preached from. | In the sermon's record. |
| <a id="picture"></a>Picture | `picture` | The sermon's picture: a slide or a thumbnail. | In a file of its own in `data/`, which the record points to. |
| <a id="places"></a>Places | `places` | Where the sermon is posted: one entry for each place. | In the sermon's record. |
| <a id="plays_at"></a>Somewhere to play it | `plays_at` | True when at least one place can be played from: an audio address, or a YouTube id. | Nowhere: it is worked out from other pieces. |
| <a id="published"></a>Published | `published` | When the sermon first went out. | In the sermon's record. |
| <a id="recording"></a>Recording | `recording` | The audio or video file of the sermon that the runner holds. | On the working machine only, in `work/<sermon>/`. Never in the repository. |
| <a id="sections"></a>Sections | `sections` | Stretches of the sermon that teach on a topic, with their times. | In the sermon's record. |
| <a id="speaker"></a>Speaker | `speaker` | Who preached. | In the sermon's record. |
| <a id="subtitles"></a>Subtitles | `subtitles` | A subtitle file made from the transcript. | On the working machine only, in `work/<sermon>/`. Never in the repository. |
| <a id="summary"></a>Summary | `summary` | A short general write-up of what the sermon teaches, from the transcript only. | In the sermon's record. |
| <a id="title"></a>Title | `title` | The sermon's title, as the church words it. | In the sermon's record. |
| <a id="topical"></a>Topical | `topical` | True when the sermon draws on several passages and is not preached from one. | In the sermon's record. |
| <a id="topics"></a>Topics | `topics` | What the sermon as a whole is about, from the church's topic list. | In the sermon's record. |
| <a id="transcript"></a>Transcript | `transcript` | What was said, as timed sentences. | In a file of its own in `data/`, which the record points to. |
| <a id="video"></a>Video | `video` | A video of the sermon made for places that only take video: the sermon's picture over its audio. For a sermon recorded on video it is the recording itself. | On the working machine only, in `work/<sermon>/`. Never in the repository. |
| <a id="wording"></a>Wording | `wording` | The title and words to post in each place, written from the transcript. | In the sermon's record. |

The exact shape of each piece is in `contracts/pieces/<name>.json`, and [the data format](data-format.md) shows a whole record.

## The tasks

### Build the website

`build-the-website`. Build the searchable website from every sermon that has a title, a date and somewhere to play.

- **Works on:** every sermon it is run for, at once.
- **Needs:** [title](#title), [date](#date), [somewhere to play it](#plays_at).
- **Uses when the sermon has them:** [transcript](#transcript), [summary](#summary), [topics](#topics), [sections](#sections), [picture](#picture), [where the sermon is](#bounds).
- **Tools that do it:** [sermon-index](tools.md#sermon-index).

### Cut the recording

`cut-the-recording`. Trim the recording to the sermon, and move every time that was measured on the longer recording: the transcript, the sections, and the offset of each place that still holds the longer one.

- **Works on:** one sermon at a time.
- **Needs:** [recording](#recording), [where the sermon is](#bounds).
- **Uses when the sermon has them:** [transcript](#transcript), [sections](#sections), [places](#places).
- **Changes:** [recording](#recording), [transcript](#transcript), [where the sermon is](#bounds), [sections](#sections), [places](#places).
- **Tools that do it:** [cut-recording](tools.md#cut-recording).

### Fetch the recording

`fetch-the-recording`. Download the sermon from where it plays, so the runner holds the file.

- **Works on:** one sermon at a time.
- **Needs:** [somewhere to play it](#plays_at).
- **Gives:** [recording](#recording).
- **Tools that do it:** [fetch-recording](tools.md#fetch-recording).

### Grab a frame

`grab-a-frame`. Take one still picture out of a video recording.

- **Works on:** one sermon at a time.
- **Needs:** [recording](#recording).
- **Gives:** [picture](#picture).
- **Tools that do it:** [grab-frame](tools.md#grab-frame).

### Import an archive

`import-an-archive`. Take a folder of recordings the church holds, with a list of their details, and start a record for each.

- **Works on:** it begins sermons: each thing it finds gets a record.
- **Gives:** [recording](#recording), [date](#date), [title](#title).
- **Gives when it is there to be found:** [speaker](#speaker), [passage](#passage).
- **Tools that do it:** [import-archive](tools.md#import-archive).

### Import what is already posted

`import-posted-sermons`. Read a place the church already posts to and start a record for each sermon found there.

- **Works on:** it begins sermons: each thing it finds gets a record.
- **Gives:** [title](#title), [date](#date), [places](#places).
- **Gives when it is there to be found:** [speaker](#speaker), [passage](#passage), [description](#description), [length](#duration), [published](#published), [picture](#picture).
- **Tools that do it:** [import-podcast](tools.md#import-podcast), [import-youtube](tools.md#import-youtube).

### Level the audio

`level-the-audio`. Bring the recording to a set loudness and report what was measured.

- **Works on:** one sermon at a time.
- **Needs:** [recording](#recording).
- **Gives:** [loudness](#loudness).
- **Changes:** [recording](#recording).
- **Tools that do it:** [level-audio](tools.md#level-audio).

### Make a slide

`make-a-slide`. Make the sermon's picture from its details.

- **Works on:** one sermon at a time.
- **Needs:** [title](#title).
- **Uses when the sermon has them:** [passage](#passage), [speaker](#speaker), [date](#date).
- **Gives:** [picture](#picture).
- **Tools that do it:** [slide-designed](tools.md#slide-designed), [slide-plain](tools.md#slide-plain).

### Make a video

`make-a-video`. Make a video of the sermon from its audio and its picture, for places that only take video.

- **Works on:** one sermon at a time.
- **Needs:** [recording](#recording), [picture](#picture).
- **Gives:** [video](#video).
- **Tools that do it:** [make-video](tools.md#make-video).

### Make subtitles

`make-subtitles`. Write a subtitle file from the transcript.

- **Works on:** one sermon at a time.
- **Needs:** [transcript](#transcript).
- **Gives:** [subtitles](#subtitles).
- **Tools that do it:** [make-subtitles](tools.md#make-subtitles).

### Post to a place

`post-to-a-place`. Put the recording up in one place with its wording, and bring back the link.

- **Works on:** one sermon at a time.
- **Needs:** [recording](#recording), [wording](#wording).
- **Uses when the sermon has them:** [video](#video), [picture](#picture), [subtitles](#subtitles), [title](#title), [date](#date).
- **Gives:** [places](#places).
- **Tools that do it:** [post-facebook](tools.md#post-facebook), [post-podcast](tools.md#post-podcast), [post-youtube](tools.md#post-youtube).

### Publish the data

`publish-the-data`. Send what has changed in the church's folder to its repository, so the website is rebuilt with it.

- **Works on:** every sermon it is run for, at once.
- **Uses when the sermon has them:** [title](#title).
- **Tools that do it:** [push-to-github](tools.md#push-to-github).

### Read details from a picture

`read-details-from-a-picture`. Read the title, speaker and passage that a picture shows. Anything it does not show comes back as not found.

- **Works on:** one sermon at a time.
- **Needs:** [picture](#picture).
- **Gives when it is there to be found:** [title](#title), [speaker](#speaker), [passage](#passage).
- **Tools that do it:** [read-picture](tools.md#read-picture).

### Read the transcript

`read-the-transcript`. Read the transcript once and give back any of: a summary, topics, sections, the passage, a tidied title, and where the sermon is in the recording. A step may ask for only some of them.

- **Works on:** one sermon at a time.
- **Needs:** [transcript](#transcript).
- **Uses when the sermon has them:** [title](#title), [speaker](#speaker), [passage](#passage), [length](#duration), [picture](#picture).
- **Gives:** [summary](#summary).
- **Gives when it is there to be found:** [topics](#topics), [sections](#sections), [passage](#passage), [topical](#topical), [title](#title), [where the sermon is](#bounds).
- **Tools that do it:** [read-transcript](tools.md#read-transcript).

### Retire a posting

`retire-a-posting`. Hide or take down an earlier posting, such as a live stream replaced by a clean copy.

- **Works on:** one sermon at a time.
- **Needs:** [places](#places).
- **Changes:** [places](#places).
- **Tools that do it:** [hide-stream](tools.md#hide-stream).

### Take in a recording

`take-in-a-recording`. A person hands over a recording, with whatever details they have. This starts the sermon's record.

- **Works on:** it begins sermons: each thing it finds gets a record.
- **Gives:** [recording](#recording).
- **Gives when it is there to be found:** [date](#date), [title](#title), [speaker](#speaker), [passage](#passage).
- **Tools that do it:** [take-in](tools.md#take-in).

### Transcribe

`transcribe`. Turn the recording into timed sentences.

- **Works on:** one sermon at a time.
- **Needs:** [recording](#recording).
- **Uses when the sermon has them:** [title](#title), [speaker](#speaker), [passage](#passage).
- **Gives:** [transcript](#transcript).
- **Tools that do it:** [transcribe](tools.md#transcribe).

### Write the posts

`write-the-posts`. Write the title and words for each place the sermon will be posted, from the transcript and adding nothing the preacher did not say.

- **Works on:** one sermon at a time.
- **Needs:** [title](#title).
- **Uses when the sermon has them:** [summary](#summary), [transcript](#transcript), [speaker](#speaker), [passage](#passage), [sections](#sections).
- **Gives:** [wording](#wording).
- **Tools that do it:** [write-posts](tools.md#write-posts).
