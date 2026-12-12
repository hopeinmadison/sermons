# The data format

In Sermon Kit a church's sermons are plain JSON files in `data/`, at the top of its
repository. Any tool, agent or person may read and write them, as long as they keep to
this format. It belongs to no one tool. This page is for anyone writing a tool or agent
that works on them; a church using the tools as they come does not need it.

After writing anything, run the check, from `tools/sermon-index`:

```sh
uv run python -m sermons.check
```

It reports an error for anything that would break the site or lose a sermon, and a warning
for anything odd but harmless. It changes nothing. Fix every error before pushing.

## Layout

| Path | Holds |
| --- | --- |
| `data/sermons/<id>.json` | One sermon's details. Required for the sermon to exist. |
| `data/transcripts/<id>.json` | Its transcript. Optional; the page says so when missing. |
| `data/summaries/<id>.json` | Its summary, topics and sections. Optional. |
| `data/topics.json` | The list of topics sermons are tagged from. |
| `data/overrides.json` | Corrections made by hand. Optional. |

All files are UTF-8.

## The sermon id

`<date>-<title-slug>`, such as `2026-03-08-the-good-shepherd`. The date is the day the
sermon was preached, in the church's time zone. The slug is the title in lower case with
every run of other characters turned into one hyphen, cut to 60 characters. If two sermons
would get the same id, the later one ends in `-2`, then `-3`.

The id is the file name in every folder and the last part of the page's address. Once a
sermon is published, never change its id: links to the page would break.

## `data/sermons/<id>.json`

```json
{
  "id": "2026-03-08-the-good-shepherd",
  "guid": "c8c4b591-d92f-44b7-a103-b7876a4caaa9",
  "title": "The Good Shepherd",
  "date": "2026-03-08",
  "published": "2026-03-08T17:37:47+00:00",
  "speaker": "John Smith",
  "passage": "John 10:1-18",
  "summary": "",
  "duration": 2043,
  "audio_url": "https://example.org/audio/good-shepherd.mp3",
  "audio_bytes": 32703633,
  "link": "https://example.org/episodes/good-shepherd",
  "image": "https://example.org/art/good-shepherd.jpg"
}
```

| Key | Required | Meaning |
| --- | --- | --- |
| `id` | yes | The sermon id. Must match the file name. |
| `guid` | yes | The source's own lasting id for the sermon: the podcast episode's guid, or the YouTube video id. No two sermons may share one. Sync uses it to recognise a sermon it has seen. |
| `title` | yes | The title as the church gave it. Do not reword it. |
| `date` | yes | `YYYY-MM-DD`, in the church's time zone. |
| `published` | yes | When it was published, as an ISO 8601 time with an offset. Sermons are listed newest first by this. |
| `speaker` | yes | The preacher's name, or `""` when unknown. |
| `passage` | yes | The Scripture the sermon is preached from, such as `"John 10:1-18"`, several joined with `"; "`, or `""`. Only the reference, never the text. |
| `summary` | yes | A summary from the source's description, or `""`. One in `data/summaries/` replaces it. |
| `duration` | yes | Length in seconds. `0` when unknown. |
| `audio_url` | yes | Address of the audio file the page plays, or `""` for a YouTube sermon. |
| `audio_bytes` | no | Size of that file. `0` when unknown. |
| `link` | yes | The sermon's page at the podcast host or on YouTube, or `""`. |
| `image` | yes | Address of the sermon's picture, or `""`. |
| `youtube_id` | no | The YouTube video id. When set, the page shows the video. |
| `source_file` | no | The name of the recording this sermon was made from, as it was handed over. |
| `published_to` | no | Where the recording has been published, as `{"youtube": "https://...", "spotify": "https://...", "facebook": "https://..."}`. |
| `hidden` | no | `true` leaves the sermon out of the site. |
| `transcript_note` | no | A line shown under the transcript, such as `"Ended early due to recording failure"`. |
| `sermon` | no | `{"start": 1680, "end": 4370}`: where the sermon sits in a recording of a whole service, in seconds. A correction made by hand. |

A sermon needs an `audio_url` or a `youtube_id`, or its page has nothing to play.

### For an agent that publishes recordings

No tool here publishes recordings yet; a guide for an agent that does is planned. These
two keys are ready for it. `source_file` and `published_to` are how work is never done
twice:

- Before starting on a recording, look for a record whose `source_file` is its name. If
  there is one, the recording has been started. Carry on from what `published_to` lacks.
- Write each place's link into `published_to` as soon as that place confirms it, before
  starting the next place.
- A sermon is finished when every place the church publishes to has a link.

Sync keeps both keys when it updates a record from the feed or playlist.

## `data/transcripts/<id>.json`

```json
{
  "model": "large-v3-turbo",
  "duration": 2042.61,
  "segments": [
    [0.72, 8.88, "Good morning. Please turn in your Bibles to John chapter 10."],
    [11.14, 18.14, "We have been walking through this Gospel since the spring."]
  ]
}
```

- `model`: the name of what transcribed it.
- `duration`: length of the recording in seconds.
- `segments`: a list of `[start seconds, end seconds, text]`, in order, each about one
  sentence long. The page groups them into paragraphs and a click plays from `start`.

Scripture read aloud stays in the transcript as it was spoken.

## `data/summaries/<id>.json`

```json
{
  "model": "gemini-4-hydrogen",
  "summary": "John walks through Jesus' claim to be the good shepherd ...",
  "title": "The Good Shepherd",
  "anchor": "John 10:1-18",
  "topics": ["Jesus Christ", "Assurance"],
  "sections": [
    {"topic": "False Teaching", "start": 536, "end": 663, "note": "Hired hands who flee"}
  ]
}
```

| Key | Required | Meaning |
| --- | --- | --- |
| `summary` | yes | A short paragraph, using only what is in the transcript. |
| `model` | yes | The name of what wrote it. |
| `topics` | no | The sermon's main topics, by their exact names in `data/topics.json`. |
| `sections` | no | Parts of the sermon about another topic: `topic`, `start` and `end` in seconds, and a short `note`. `start` must be the start of a transcript paragraph. |
| `title` | no | The title with a Scripture reference or the church's name trimmed off. It may only drop words, never add or change them, unless `title_from` is `"image"`. |
| `title_from` | no | `"image"` when the title was copied from the sermon's picture. |
| `anchor` | no | The passage the sermon is preached from. Used when the sermon's own details give none. |
| `topical` | no | `true` when the sermon is not preached from one passage. |
| `sermon` | no | `{"start": ..., "end": ...}`: where the sermon sits in a whole service, when `[features] sermon_only` is on. |

Write these with `uv run python -m sermons.summarize`, which checks each of those rules as
it saves. Writing the file by hand skips those checks.

## `data/topics.json`

A list of groups: `{"group": "Knowing God", "topics": [{"name": "Grace", "about": "one
line shown on the site", "synonyms": ["other", "words", "people", "search"]}]}`. A topic's
name appears once. A topic named in a summary but missing here is left out of the site.

## `data/overrides.json`

Corrections keyed by sermon id. Each entry's keys replace the same keys in that sermon's
record the next time sync runs:

```json
{
  "2021-02-07-power-of-the-blood": { "speaker": "Jane Doe" },
  "2021-01-24-a-certain-hope": { "hidden": true }
}
```

## What is never stored

- Audio or video. They play from the podcast host or YouTube.
- The text of a copyrighted Bible translation, the ESV above all.
- Scripture references found in a transcript. They are found afresh at every build.
- Keys, passwords or sign-in codes.
