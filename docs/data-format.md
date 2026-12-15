# The data format

The files in `data/`, for anyone writing a tool or an agent that reads or adds to a
church's sermons. This is data format 2. The shape of every piece is also a JSON Schema
in `contracts/pieces/`, which is what the kit checks against;
`uv run kit pieces --schema` prints them.

```
data/
  kit.json                  the format's version: {"format": 2}
  topics.json               the church's list of topics
  sermons/<id>.json         one record for each sermon
  transcripts/<id>.json     its transcript
  pictures/<id>.jpg         its picture
work/
  <id>/                     its recording and working files. Never pushed.
```

All files are UTF-8 JSON. `uv run kit check` checks every one of them and changes
nothing.

## Writing to a record

Prefer the kit's commands to writing a record's file yourself. They keep the rules, check
the shape, and note what filled each piece:

- `uv run kit set SERMON PIECE VALUE` for a person's word.
- A tool, run by a flow or by `uv run kit use`, for anything a program or an agent works
  out. [Your own tool](contributing.md) says how to make one.

A program that writes records directly must keep the rules in "What filled each piece"
below, and should run `uv run kit check` afterwards.

## The sermon's id

`<date>-<title in lower case, joined by hyphens>`, such as
`2026-03-08-the-good-shepherd`. It is the name of the sermon's files and the last part of
its page's address, so it never changes once the sermon is public. Two sermons on one day
with one title get `-2` on the second.

A recording taken in before its title is known gets a stand-in id made from the date and
the word `sermon`. The kit gives it its real id when the title arrives, and before the
sermon is public.

## A record

`data/sermons/<id>.json`. Only `id` is always there. Every other key is written when the
sermon has that piece, in this order:

```json
{
 "id": "2026-03-08-the-good-shepherd",
 "title": "The Good Shepherd",
 "date": "2026-03-08",
 "speaker": "John Smith",
 "passage": "John 10:1-18",
 "topical": false,
 "description": "The words the church posted with it.",
 "summary": "In this sermon on John 10, John shows ...",
 "topics": ["The Person of Christ", "Assurance"],
 "sections": [
  {"topic": "The Gospel", "start": 1412, "end": 1630, "note": "The shepherd lays down his life"}
 ],
 "duration": 2412.5,
 "published": "2026-03-08T18:30:00+00:00",
 "recording": {"file": "leveled.mp3", "original": "Sunday morning.wav", "kind": "audio", "duration": 2412.5},
 "video": {"file": "video.mp4"},
 "loudness": -16.1,
 "transcript": {"file": "transcripts/2026-03-08-the-good-shepherd.json", "model": "large-v3-turbo", "duration": 2412.4},
 "picture": {"file": "pictures/2026-03-08-the-good-shepherd.jpg"},
 "subtitles": {"file": "subtitles.srt"},
 "places": {
  "youtube": {
   "id": "abc123XYZ_0",
   "url": "https://www.youtube.com/watch?v=abc123XYZ_0",
   "at": "2026-03-08T13:20:00-05:00",
   "title": "The Good Shepherd | John 10:1-18",
   "words": "The words posted under the video."
  },
  "podcast": {
   "id": "the-episode's-own-id",
   "url": "https://example.org/episodes/the-good-shepherd",
   "audio": "https://example.org/audio/the-good-shepherd.mp3",
   "bytes": 38600000
  }
 },
 "flow": {
  "name": "weekly",
  "steps": {
   "take-in": {"at": "2026-03-08T17:40:00+00:00", "tool": "take-in", "by": "tool"},
   "approve": {"at": "2026-03-08T18:05:00+00:00", "by": "the pastor", "note": "by email"}
  }
 },
 "filled": {
  "summary": {"by": "agent", "tool": "read-transcript", "at": "2026-03-08T17:52:00+00:00", "model": "the agent's model"},
  "loudness": {"by": "tool", "tool": "level-audio", "at": "2026-03-08T17:44:00+00:00"},
  "places.youtube": {"by": "agent", "tool": "post-youtube", "at": "2026-03-08T18:20:00+00:00"}
 }
}
```

### The sermon's details

| Key | What it holds |
| --- | --- |
| `title` | The sermon's title, as the church words it. Never blank. |
| `date` | The day it was preached, in the church's time zone: `2026-03-08`. |
| `speaker` | Who preached. Never blank. |
| `passage` | The passage it is preached from: `"Ephesians 6:10-20"`. Several are joined with `"; "`. |
| `topical` | `true` when the sermon draws on several passages and is not preached from one. |
| `description` | The church's own words about the sermon, as it was posted. |
| `summary` | A short write-up of what the sermon teaches, from the transcript only. Never blank. |
| `topics` | What the sermon as a whole is about: names from `data/topics.json`. |
| `sections` | Stretches of the sermon that teach on a topic: each has `topic`, `start` and `end` in seconds, and an optional `note`. |
| `duration` | How long the sermon runs, in seconds. |
| `published` | When it first went out, as a time with its zone. |
| `bounds` | For a recording of a whole service: where the sermon is in it, as `start` and `end` in seconds of the transcript. |
| `loudness` | The recording's measured loudness, in LUFS. |

### Pieces kept in other files

| Key | What it holds |
| --- | --- |
| `transcript` | `file` (inside `data/`), the `model` that made it, and its `duration`. The sentences are in the file. |
| `picture` | Either `file` (a compressed copy inside `data/`, at most about 400 KB) or `url` (a public address that begins `https://`). |
| `recording` | `file` (its name inside `work/<id>/`), `original` (the name it arrived with), `kind` (`"audio"` or `"video"`) and `duration`. |
| `video` | `file`: a video made for places that only take video, inside `work/<id>/`. |
| `subtitles` | `file`: a subtitle file, inside `work/<id>/`. |

`work/` is never pushed, so a record can name a recording that only one machine holds.
The kit treats a sermon as having its recording only on the machine where the file is.

### Places

`places` maps the name of each place the sermon is posted (`youtube`, `podcast`,
`facebook`, or any name a church chooses) to an entry. Every key in an entry is optional:

| Key | What it holds |
| --- | --- |
| `id` | The place's own id for the post: a YouTube video id, a podcast episode's id. |
| `url` | The post's public address, beginning `https://`. |
| `audio` | The address of an audio file that plays directly, beginning `https://`. |
| `bytes` | The size of that audio file. |
| `offset` | Seconds to add to the transcript's times when playing from this place. A place that still holds the whole service, after the sermon was cut out, has the sermon's start here. |
| `at` | When it was posted there, as a time with its zone. |
| `hidden` | `true` when the post is no longer shown to the public there, so the website does not play from it. |
| `title`, `words` | The title and the words written for this place. This is the piece called `wording`. |

**A sermon can be played** when a place has an `audio` address, or is a YouTube video
with an `id` (the place named `youtube`, or any place whose `url` is a YouTube address),
and that place is not hidden.

**A sermon is on the website** once it has a title, a date and somewhere to play, and is
not hidden.

### Other keys

| Key | What it holds |
| --- | --- |
| `hidden` | `true` to keep the sermon off the website and out of the flows. |
| `note` | A line shown under the transcript, such as "The recording ends early." |
| `flow` | The flow the sermon is on (`name`) and each step done (`steps`), with when (`at`), the `tool`, and who (`by`). A pause notes who said yes. `finished` is when the sermon finished the flow; from then on, steps added to the flow are not its to do. |
| `filled` | What filled each piece. See below. |

## What filled each piece

`filled` has an entry for each piece that a tool or an agent gave:

```json
"summary": {"by": "agent", "tool": "read-transcript", "at": "2026-03-08T17:52:00+00:00", "model": "the agent's model"}
```

| Key | What it holds |
| --- | --- |
| `by` | `"tool"` (a program), `"agent"` (an agent or a language-model service) or `"person"`. |
| `tool` | The tool that gave it. |
| `at` | When. |
| `model` | For `"agent"`: the model that answered. |
| `was` | The short value that was there before, when a tool replaced another tool's. |

A place's entry is noted as `places.<place>`, and its wording as `wording.<place>`.

The rules:

- **A piece with no entry in `filled` is a person's word.** That is the default, so a
  record written by hand needs no `filled` at all.
- **A person's word is not replaced** by a tool or an agent. The kit refuses, and says
  that the piece was kept.
- **A tool's piece can be replaced** by another tool's, by an agent's, or by a person's.
- **The exception** is a task whose whole purpose is to change a piece: levelling changes
  the recording, and cutting moves the transcript's times. Those go ahead, and the piece
  stays the person's.

## A transcript

`data/transcripts/<id>.json`: the model that made it, the length of the recording it was
made from, and one sentence to a line.

```json
{
 "model": "large-v3-turbo",
 "duration": 2412.4,
 "segments": [
  [6.77, 10.63, "Good morning. Please turn with me to John chapter ten."],
  [11.96, 18.22, "This morning we come to one of the best known pictures in all of Scripture."]
 ]
}
```

Each segment is `[start, end, text]`, with times in seconds from the start of the
recording the transcript was made from. Segments are in order. Each is about a sentence;
the website shows them as paragraphs and plays from a sentence when it is clicked.

## A picture

`data/pictures/<id>.jpg`: a JPEG no larger than 1920 by 1080 and about 400 KB. The kit
compresses whatever it is given to fit. A sermon whose picture is on the web already can
point to it with `url` instead, and nothing is stored.

## The topic list

`data/topics.json` is a list of groups, each with its topics:

```json
[
 {
  "group": "Knowing God",
  "topics": [
   {
    "name": "God's Sovereignty",
    "about": "God's rule over all things, and his plan that cannot fail.",
    "synonyms": ["sovereign", "providence", "God's will", "election"]
   }
  ]
 }
]
```

A sermon's `topics` and its sections' `topic` are names from this list. The website
leaves out a name that is not on it, and `uv run kit check` warns. `synonyms` help the
reader choose a topic and help people find it in search. No two topics share a name.

## `kit.json`

`{"format": 2}`. It tells the kit which format the folder is in. A `data/` folder
without it, with `data/summaries/` beside the sermons, is in the earlier format;
`uv run kit migrate` brings it up to date ([Updating](updating.md)).
