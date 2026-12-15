# Make your own

The kit comes with pieces of sermon data, tasks, tools and a website. When your church
needs something they do not cover, or needs it done its own way, make it. What a church
makes for itself is built in the same formats as the kit's own, lives in one folder,
`custom/`, and is as much a part of the church's kit as anything that came with it: a
flow names it, `uv run kit check` checks it, and an update never touches it.

This page is written for whoever makes the thing: a person who programs a little, or the
church's AI agent. Look first at what exists ([The tools](tools.md),
[Pieces and tasks](tasks.md)). A setting on an existing tool is often all that is
needed, and so is a change to what an agent is asked, which needs no new tool at all
([Settings](settings.md#shaping-what-an-agent-is-asked)).

## What a church can make

| What | For | Where it goes | What it is called |
| --- | --- | --- | --- |
| [A piece of sermon data](#a-piece-of-sermon-data) | Something your church keeps about each sermon that the kit does not: questions for small groups, the songs sung, a link to the handout. | `custom/pieces/<name>.json` | `custom-<name>` |
| [A task](#a-task) | A job the kit has no task for: filing the recording away, emailing the preacher the transcript. | `custom/tasks/<name>.json` | `custom-<name>` |
| [A tool](#a-tool) | A way of doing a task, the kit's or your own: a program, a job for the agent, or a person handing something over. | `custom/tools/<name>/` | `custom-<name>` |
| [A check](#a-check) | A rule every sermon is held to before the website is published: "every sermon has a passage". | `custom/checks/<name>.toml` | `custom-<name>` |
| [A product](#a-product) | Something made from the sermon data for people to use, beside the website. | `custom/products/<name>/` | `custom-<name>` |

Three more things a church shapes are settings, with nothing to build: what an agent is
asked ([Settings](settings.md#shaping-what-an-agent-is-asked)), the church's own flows
([Your own flow](your-own-flow.md)), and sections of its own on each sermon's page
([Sections of your own](../products/sermon-index/docs/sections.md)).

## The name: `custom-` in front

You name a thing by its file or folder: `custom/tools/slide-by-book/`. The kit puts
`custom-` in front, and everywhere the thing is called, it is called by that name:

```toml
[steps.slide]
tool = "custom-slide-by-book"
```

```sh
uv run kit use custom-slide-by-book latest
uv run kit tool custom-slide-by-book
```

Its settings are `config/custom-slide-by-book.toml`, and its files are in
`resources/custom-slide-by-book/`. Inside its own file, write the plain name
(`name = "slide-by-book"`), or leave `name` out.

The reason is updates. A church's own thing can never have the same name as one of the
kit's, now or later. If a later version of the kit comes with a tool that does what
yours does, yours carries on exactly as before, and your flow still names it. You can
then try the kit's beside it and decide which your church uses.

## A piece of sermon data

A piece is one thing known about a sermon, with a fixed shape. A church's own piece is
kept in the sermon's record, under its name, beside the kit's pieces.

`custom/pieces/questions.json`:

```json
{
  "title": "Questions",
  "about": "Questions for small groups to talk over after hearing the sermon.",
  "schema": {"type": "array", "items": {"type": "string"}, "minItems": 1}
}
```

| Key | What it holds |
| --- | --- |
| `title` | A word or two for lists. |
| `about` | What the piece is, in a sentence. A tool's author and an agent both read this. |
| `schema` | The piece's shape, as [JSON Schema](https://json-schema.org/understanding-json-schema/). Required. |

Some shapes to start from:

| The piece is | `schema` |
| --- | --- |
| Text | `{"type": "string", "minLength": 1}` |
| A list of text | `{"type": "array", "items": {"type": "string"}, "minItems": 1}` |
| A link | `{"type": "object", "required": ["url"], "properties": {"url": {"type": "string", "pattern": "^https://"}, "label": {"type": "string"}}, "additionalProperties": false}` |
| Yes or no | `{"type": "boolean"}` |
| A number | `{"type": "number", "minimum": 0}` |

The piece is `custom-questions` from then on, and it is held to its shape as strictly as
the kit's own pieces are:

```sh
uv run kit pieces                         # it is in the list
uv run kit set latest custom-questions '["What did you hear?", "What will you do about it?"]'
uv run kit show latest
uv run kit check                          # every sermon's questions are checked against the shape
```

A value that does not fit is refused when it is set, refused when a tool hands it back,
and reported by `uv run kit check` if it is written into a record by hand.

What can then be done with it:

- a tool can give it, or need it ([A task](#a-task), [A tool](#a-tool));
- a check can require it ([A check](#a-check));
- the website can show it on each sermon's page
  ([Sections of your own](../products/sermon-index/docs/sections.md)).

Keep the piece small. Anything large (a document, a picture, a recording) belongs where
it is already kept, with a link to it in the piece.

## A task

A task is one job done on a sermon, and its contract says what the job needs and what it
hands back. Make a task when no task of the kit's describes the job
(`uv run kit tasks` lists them). To do one of the kit's tasks another way, you need only
a tool.

`custom/tasks/write-questions.json`:

```json
{
  "title": "Write the questions",
  "about": "Write questions for small groups from what the sermon teaches.",
  "needs": ["transcript"],
  "uses": ["passage", "summary"],
  "gives": ["custom-questions"]
}
```

| Key | What it holds |
| --- | --- |
| `title`, `about` | Required. What the job is. |
| `needs` | Pieces the sermon must have before the job can be done. A tool that does the task is not run until then. |
| `uses` | Pieces handed to the tool when the sermon has them. |
| `gives` | What the job is there to hand back. If a tool hands back nothing for one of these, the step is not done. |
| `may_give` | What it may also hand back, when it is there to be found. |
| `changes` | Pieces it takes and hands back altered. |
| `scope` | `"sermon"` (the default): one sermon at a time. `"start"`: it begins sermons. `"collection"`: every sermon that is ready, at once. |

A piece is named as `uv run kit pieces` prints it: the kit's plainly, your own with
`custom-` in front. A task may give nothing at all, when the job is done for its own
sake and leaves nothing on the record: moving the recording to the church's archive is
one.

The task is `custom-write-questions`. `uv run kit tasks custom-write-questions` shows
its contract, and a tool does it.

## A tool

A tool is a folder in `custom/tools/`. Inside it:

| File | What it is |
| --- | --- |
| `tool.toml` | Always there. Says which task the tool does, what kind of thing does the work, its settings and its set-up. |
| `tool.py` | For a program: the code. |
| `prompt.md` | For a job the agent does: the instructions the agent follows. |

There are three kinds:

- **`program`**: code does the work. Free to run, and the same every time.
- **`agent`**: the agent running the kit does the work, following `prompt.md`. Use it for
  judgement (writing, reading a picture) and for anything done through the agent's own
  connections (posting to a site).
- **`person`**: someone hands something over, and code records it.

A tool does one task, the kit's or one of your own, and the task's contract says what
the tool is given and what it must hand back:

```sh
uv run kit tasks                 # every task, and the tools that do it
uv run kit tasks make-a-slide    # one task's contract
```

```
Make a slide (make-a-slide)
Make the sermon's picture from its details.
  needs: title
  uses when there: passage, speaker, date
  always gives: picture
  gives when found: nothing
  changes: nothing
  tools: slide-designed, slide-plain
```

The kit checks everything a tool hands back against the contract, and saves nothing that
does not fit. [Pieces and tasks](tasks.md) has every contract of the kit's and the exact
shape of every piece.

### A program: a worked example

A church that preaches through books has artwork for each series, and wants each
sermon's picture to be the one for its book. That is the kit's task `make-a-slide`, done
another way.

`custom/tools/slide-by-book/tool.toml`:

```toml
name = "slide-by-book"
task = "make-a-slide"
kind = "program"
title = "Use the picture for the book"
about = "The sermon's picture is the church's own picture for the book of the Bible it is preached from. The pictures are kept in resources/custom-slide-by-book/ and named for the book: john.jpg, 1-corinthians.jpg."
best = "A church that preaches through books and has artwork for each series."
cost = "Free."

[settings.fallback]
about = "The picture for a sermon with no passage, or from a book with no picture of its own: a file's name in resources/custom-slide-by-book/, without .jpg."
default = "default"

[[setup]]
what = "The fallback picture is in resources/custom-slide-by-book/"
check = "file:default.jpg"
how = "Put a picture named default.jpg in resources/custom-slide-by-book/."
```

`custom/tools/slide-by-book/tool.py`:

```python
"""The sermon's picture is the church's own picture for the book it is preached from."""

from __future__ import annotations

import re


def run(job) -> dict:
    passage = job.needs.get("passage") or ""
    # "1 Corinthians 13:1-7; John 3:16" -> "1-corinthians"
    book = re.sub(r"[\s\d:,-]+$", "", passage.split(";")[0]).strip().lower().replace(" ", "-")
    for name in (book, job.settings["fallback"]):
        picture = job.resources / f"{name}.jpg"
        if name and picture.is_file():
            job.log(f"using {picture.name}")
            return {"picture": {"file": str(picture)}}
    return {"picture": None}  # not found; never a guess
```

That is the whole tool. Try it:

```sh
uv run kit check                                 # is the tool well formed?
uv run kit tool custom-slide-by-book             # its settings in force, and its set-up
uv run kit use custom-slide-by-book latest       # run it on the newest sermon, outside any flow
```

```
  using colossians.jpg
  picture: saved
Done.
```

Then name it in the flow in place of the kit's slide tool, and write the flow's page
again:

```toml
[steps.slide]
tool = "custom-slide-by-book"
after = ["read"]
```

```sh
uv run kit flows write
```

### `tool.toml`, key by key

| Key | What it holds |
| --- | --- |
| `name` | The folder's name. Lower-case words joined by hyphens. May be left out. |
| `task` | The task it does, by the name `uv run kit tasks` prints. |
| `kind` | `"program"`, `"agent"` or `"person"`. |
| `title` | A few words for lists and for the flow's picture. |
| `about` | What it does, in a sentence or two, for someone choosing between tools. |
| `best` | Where it works best. |
| `cost` | What it costs to run, in money and time. |
| `answer` | For an agent's tool: `"json"` (the default) or `"text"`, when the agent writes prose that the tool's code then reads. |
| `service` | For an agent's tool: `true` lets the church choose a language-model service to answer in the agent's place. The tool then also has the settings `answered_by` and `model`. |
| `place` | For a tool that posts: the name the place has in a sermon's record. |

`title`, `about`, `task` and `kind` are required. `best` and `cost` are what a church
reads when it chooses, so fill them in.

**Settings.** Each is a table, `[settings.<name>]`:

| Key | What it holds |
| --- | --- |
| `about` | Required. What the setting is, in words the church can act on. |
| `default` | The value when the church gives none. Its kind (text, number, true or false, list) is the kind the church's value must be. |
| `required` | `true` when the tool cannot work until the church has filled it in. |
| `choices` | The only values allowed. |

The value in force is the tool's default, then `config/<tool>.toml`, then the flow step's
`with` ([Settings](settings.md)). The tool reads it as `job.settings["name"]`. Every
agent's tool also has the setting `instructions` without declaring it
([Settings](settings.md#shaping-what-an-agent-is-asked)).

**What a starting tool takes.** A tool that begins sermons lists what is passed to it on
the command line, as `[takes.<name>]` with `about` and, if it must be given,
`required = true`. `uv run kit start FLOW --name value` hands them over as `job.args`.

**Set-up.** Each `[[setup]]` item is one thing that must be true before the tool can
run:

| Key | What it holds |
| --- | --- |
| `what` | What must be true, as a plain statement. |
| `check` | How the kit can tell. See below. |
| `how` | What to do when it is not. |

| `check` | Is done when |
| --- | --- |
| `program:ffmpeg` | That program is installed. |
| `python:faster_whisper` | That Python package is installed. |
| `setting:design` | That setting has a value. |
| `secret:NAME` | A key of that name is in the environment or in `.env`. |
| `file:default.jpg` | That file is in `resources/<tool>/`. |
| `confirm:trial_post` | Someone has written `trial_post = true` under `[setup]` in `config/<tool>.toml`. For what only a person can vouch for. |

A step whose tool lacks set-up is not run; the kit says what is needed first. A
`confirm:` item does not stop a run, since the trial it asks for is itself a run.
`uv run kit check` warns until it is confirmed.

### What a program is given

A program's `tool.py` has one function. Which one depends on the task:

| The task works on | Function | Hands back |
| --- | --- | --- |
| One sermon (most tasks) | `run(job)` | A dictionary with a key for each piece. `{}` for a task that gives nothing. |
| Every sermon that is ready, at once (sending the data) | `run_all(job)` | The same; usually `{}`. |
| No sermon yet: it begins them | `start(job)` | A list, with one entry for each sermon found. |

`job` holds everything the tool may use:

| | |
| --- | --- |
| `job.needs` | Each piece the task needs or uses, where the sermon has it. A recording, a video or a picture is `{"file": full path, ...}`. The transcript is `{"model", "duration", "segments"}`, each segment `[start, end, text]`. |
| `job.settings` | The settings in force. |
| `job.church` | `church.toml`, as a dictionary. `job.church["church"]["name"]` is the church's name. |
| `job.record` | The sermon's whole record, to read. Do not write to it; hand pieces back. |
| `job.gives` | The pieces this run is asked for. |
| `job.work` | The sermon's working folder, `work/<id>/`. Recordings and other large files go here. It is never pushed. |
| `job.folder` | This step's own folder inside it, for scratch files. |
| `job.resources` | `resources/<tool>/`: the files the church keeps for this tool. |
| `job.log("...")` | Print a line of progress. |
| `job.batch` | For `run_all`: the sermons this run is for. |
| `job.args`, `job.records` | For `start`: what was passed on the command line, and every sermon there is. |

The rules a program keeps:

- **Hand pieces back; do not save them.** Return `{"picture": {"file": path}}` and the
  kit copies the picture in, notes what filled it, and refuses anything that does not
  fit the contract (`'speaker' is not something 'Make a slide' gives. It gives: picture.`).
- **Never guess.** Return `None` for a piece that could not be found or made.
- **Stop in plain words.** `raise SystemExit("The recording is silent, so there is nothing to level.")`
  is shown to whoever ran the step, and the step stays to be done.
- **Keep large files in `job.work`.** Hand back the file's path. The kit keeps recordings,
  videos and subtitles out of the repository, and compresses a picture to fit.
- **Do nothing twice.** A step may be run again. Write over your own earlier file; do
  not make a second one.
- **Keep keys out.** A key comes from the environment: `from kit.settings import secret`,
  then `secret("NAME")`, with a `secret:NAME` set-up item. Never print it, and never
  write it to a file.

`from kit import media` has helpers for recordings: `media.probe(path)` says what a file
is, `media.ffmpeg(...)` runs ffmpeg, `media.download(url, path)` fetches a file. Code may
be split across files in the tool's folder (`from . import helper`).

### A tool that begins sermons

`start(job)` returns a list. Each entry has the pieces found for one sermon, and how to
recognise that sermon if it already has a record:

```python
def start(job) -> list[dict]:
    return [{
        "pieces": {"title": "The Good Shepherd", "date": "2026-03-08",
                   "places": {"podcast": {"id": "episode-41", "audio": "https://example.org/41.mp3"}}},
        "match": {"place": "podcast", "id": "episode-41"},
    }]
```

`match` is `{"place": name, "id": the place's own id}` for something found where it is
posted, or `{"original": file name}` for a recording handed over. A sermon that is
already known is refreshed, and only in the pieces this same tool gave it; a person's
word and other tools' work are left alone. `tools/import-podcast/` and `tools/take-in/`
are the ones to read.

### A job for the agent

An agent's tool is a `tool.toml` and a `prompt.md`. The prompt is the description any
agent follows, so write it for an agent that has never seen the church: what to do, what
to use, the rules, and what to hand back.

`custom/tools/questions/tool.toml`, for the task made above:

```toml
task = "custom-write-questions"
kind = "agent"
title = "Write small group questions"
about = "The agent reads the sermon and writes questions for small groups to talk over."
best = "A church whose groups discuss Sunday's sermon."
cost = "The agent's own time."

[settings.how_many]
about = "How many questions to write."
default = 5
```

`custom/tools/questions/prompt.md`:

```markdown
Write $how_many questions for the small groups of $church to talk over after hearing
this sermon.

- Ask about what the sermon taught and what to do about it, in that order.
- Each is one sentence, and can be answered by someone who heard the sermon once.
- Use only what the sermon says. Do not bring in other passages or teaching.
```

In the prompt, `$name` is replaced by the setting of that name. `$church` is the
church's name, `$gives` the pieces asked for, and `$resources` the tool's folder in
`resources/`. Write `$$` for a dollar sign.

When the step comes up, the kit writes the job for the agent: the prompt with the
settings filled in, the exact shape of the answer (taken from the pieces the task
gives, so here `{"custom-questions": [...]}` with a list of text), and the material (every piece the task needs or uses
that the sermon has). The agent writes its answer to a file, and the kit checks it
against the contract like any other tool's
([Working with an AI agent](ai-agents.md)). `uv run kit tool custom-questions --prompt`
prints what the agent will be asked.

Two optional functions in a `tool.py` beside the prompt change that:

- `prepare(job)` builds the job itself, and returns
  `{"instructions": text, "material": text}`, with `"image": (mime type, bytes)` when
  there is a picture to look at. `tools/write-posts/tool.py` is a short one.
- `finish(job, text)` reads an answer written as prose (`answer = "text"`) and returns
  the pieces. `tools/read-transcript/tool.py` does this.

### Another place to post

The commonest tool a church adds. The kit's posting tools are jobs for the agent, and
one for a new place is a copy with the names changed.

1. Copy `tools/post-youtube/` to `custom/tools/post-vimeo/`.
2. In its `tool.toml`, change `name` to `post-vimeo`, `place` and the default of
   `[settings.place]` to `vimeo`, and the title and the `about` to say Vimeo. Take out
   any setting the place does not have.
3. In its `prompt.md`, say what posting to that place involves, and what comes back:
   under the place's name, an `id`, a `url` that begins `https://`, and `at`, the time it
   went up.
4. Write how this church posts there in `config/custom-post-vimeo.toml`, as `how = "..."`.
5. Have the words written for the place: in the flow's `write-posts` step,
   `with = { places = ["youtube", "vimeo"] }`. A posting tool is given the wording for
   its own place, and waits until there is some.
6. Add the step to the flow as `tool = "custom-post-vimeo"`, after the pause and whatever
   makes the video, and run `uv run kit flows write`.

Post one sermon as a trial and show the church before confirming `trial_post`
([Posting to places](publishing.md)).

### A program that posts, or sends the data

Some agents' connections ask a person to press approve for every post, and some machines
cannot `git push`. The way round both is a program of the church's own that does that
one step with a key limited to that one job
([Posting to places](publishing.md), "When a connection asks every time").

For a program that posts (`task = "post-to-a-place"`, with a `place`):

- Take the key with `secret("NAME")`, and declare it: `check = "secret:NAME"`.
- **Refuse to post twice.** Before uploading, look at the place itself for this sermon,
  not only at the record. A run that uploaded and then failed leaves a post the record
  does not know about.
- Hand back `{"places": {"<place>": {"id": ..., "url": "https://...", "at": ...}}}`.
- Use the wording exactly as it is in `job.needs["wording"]`. The church said yes to
  those words.

For a program that sends the data (`task = "publish-the-data"`), the task works on every
ready sermon at once, so the function is `run_all`. In this skeleton, `send` is yours to
write:

```python
"""Send what changed in the church's folder to its repository, without git."""

from __future__ import annotations

from kit import ROOT
from kit.check import PUBLIC_FOLDERS, Report, check_private
from kit.settings import secret


def run_all(job) -> dict:
    report = Report()
    for name in PUBLIC_FOLDERS:  # never send something private
        check_private(ROOT / name, report)
    if report.errors:
        raise SystemExit("Nothing was sent, because something private is written where the public can read it:\n  "
                         + "\n  ".join(report.errors))
    job.mark_done()  # so that what is sent already says this step is done
    try:
        send(job.settings["paths"], secret("SERMONS_TOKEN"))  # your own way of sending
    except BaseException:
        job.unmark()  # it was not sent, so the step is not done
        raise
    job.log(f"sent, for {len(job.batch)} sermons")
    return {}
```

Whatever `send` does, it must send every changed file under those paths, pictures
included, and must be able to remove and rename a file, not only add one. Send
`custom/` with the rest: it is part of the church's kit. `tools/push-to-github/` is the
kit's own, done with git.

Write the steps that made the key in `agent/setup.md`, and why the tool exists in
`agent/decisions.md` ([`agent/README.md`](../agent/README.md)).

## A check

`uv run kit check` holds every sermon to the kit's rules before the website is
published: a record is well formed, a transcript is where the record says. A check of
the church's own adds a rule of the church's. It is the thing to reach for when the
church says "this must never go out without...", and when a mistake has been made once
and should not be made again.

`custom/checks/has-passage.toml`:

```toml
title = "Every sermon has a passage"
about = "We preach through books, so a sermon with no passage is a mistake."
level = "error"
sermons = "public"
since = "2026-01-01"
needs = ["passage"]
```

| Key | What it holds |
| --- | --- |
| `title` | Required. The rule, in a few words. It is shown beside whatever the check finds. |
| `about` | Why the church has the rule. |
| `level` | `"error"` (the default): the website is not published until it is put right. `"warning"`: it is reported, and nothing is stopped. |
| `sermons` | `"public"` (the default): sermons that are on the website. `"all"`: every record. |
| `since` | Only sermons dated on or after this day. Leave it out for every sermon. |
| `needs` | Pieces each sermon must have. |
| `[shape.<piece>]` | More that a piece must fit, as JSON Schema, on top of the piece's own shape. |

A rule about a piece's shape, saved as `custom/checks/short-title.toml`:

```toml
title = "Titles fit on a slide"
level = "warning"

[shape.title]
maxLength = 60
```

For a rule those cannot say, put a Python file beside it with the same name. Its
`check(record)` is given one sermon's record and returns a line for each thing wrong.
`custom/checks/named-in-full.py`, beside `named-in-full.toml`:

```python
def check(record) -> list[str]:
    speaker = record.get("speaker", "")
    return [] if " " in speaker else [f"the speaker is {speaker!r}, not a full name"]
```

What a check finds is reported with the sermon and the rule:

```
data/sermons/2026-03-08-the-good-shepherd.json: has no passage (custom-has-passage: Every sermon has a passage)
```

`uv run kit checks` lists the church's checks. A check only reads. It never changes a
record; putting a sermon right is a person's or a tool's work
([Fixing things](fixing-things.md)).

Begin a new rule as a warning, or with `since` set to today, unless every old sermon
already passes it: an error on a sermon from years ago stops the website being
published until someone goes back and fixes it.

## A product

A tool changes a sermon's data. A **product** only reads it: it takes every sermon's
record and makes something for people to use. The website, the
[Sermon Indexer](../products/sermon-index/README.md), is the one that comes with the kit.
A church's own might be a printed index for the church library, a feed for the church's
app, or a page of this term's sermons for the bulletin.

A product is a folder in `custom/products/` with two files.

`custom/products/titles/product.toml`:

```toml
title = "A plain list of titles"
about = "Every sermon's date and title in one text file, for the church office."
reads = ["title", "date"]

[settings.heading]
about = "The first line of the list."
default = "Sermons"
```

`custom/products/titles/product.py`:

```python
from kit import records


def build(job) -> None:
    job.out.mkdir(parents=True, exist_ok=True)
    lines = [job.settings["heading"]]
    lines += [f"{r['date']}  {r['title']}" for r in records.every() if records.is_public(r)]
    (job.out / "titles.txt").write_text("\n".join(lines), encoding="utf-8")
    job.log(f"{len(lines) - 1} sermons listed")
```

| | |
| --- | --- |
| `job.out` | The folder the site is built into, `dist/`. What a product writes there is published with the website, so `titles.txt` is at the top of the church's site. |
| `job.settings` | The product's settings in force: its defaults, then `config/custom-titles.toml`. |
| `job.church` | `church.toml`, as a dictionary. |
| `job.base` | The path the site is served from, for a product that writes links. |
| `job.log("...")` | Print a line of progress. |

`reads` lists the pieces the product uses, so that a person can see what it depends on.
`[settings.<name>]` and `[[setup]]` are as for a tool.

```sh
uv run kit products                  # every product
uv run kit build custom-titles       # build this one
uv run kit build                     # build them all, the website first
```

The workflow that publishes the website runs `uv run kit build`, so a church's product
is built and published with it. The one rule a product keeps: **it reads and never
writes** a sermon's data. Work that changes a record is a tool.

## Before you rely on it

- `uv run kit check` reports anything in `custom/` that is not well formed, in plain
  words.
- `uv run kit tool NAME` shows a tool's settings in force and each set-up item, done or
  to do.
- `uv run kit use NAME SERMON` runs a tool on one sermon outside any flow. Add
  `--setting value` to try a setting for that run.
- Run it on a real sermon, of the real size, before the flow depends on it.
- Say why it exists in `agent/decisions.md`, so that whoever looks after the church's
  kit next knows it is there on purpose.

Never change anything that came with the kit (`tools/`, `products/`, `contracts/`,
`kit/`): an update replaces it, and your change with it. To do what one of the kit's
tools does differently, copy its folder into `custom/tools/` and change the copy.

Everything in `custom/` is public once it is pushed. A key, a password or a private
address never goes in it.

## Giving it back to the kit

Everything in `custom/` is in the kit's own formats so that it can become part of the
kit. A tool, a task, a piece or a check that another church could use is welcome, and
so are fixes.

- The project is at
  [github.com/solafide-dev/sermon-kit](https://github.com/solafide-dev/sermon-kit). Open
  an issue to talk a change over, or a pull request with it.
- In the kit, the thing loses its `custom-` and may be given a better name. A church
  that made it keeps its own copy under the old name for as long as it likes.
- `uv sync`, then `uv run pytest` runs the tests, and `uv run kit check` checks the
  starter itself. A tool in the kit has a test in `tests/`.
- After changing a contract, a `tool.toml` or a `product.toml`, run
  `uv run kit reference`, which writes the reference pages again, and
  `uv run kit flows write` for the example flows' pages.
- Scripture text in the kit must be public domain or licensed for this use. Copyrighted
  translations such as the ESV are never stored, shown or processed.
- Add a line to `CHANGELOG.md` saying what changed and what a church has to do.
