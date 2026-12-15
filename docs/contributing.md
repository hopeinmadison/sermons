# Your own tool

The kit's tools cover the usual work. When your church needs something they do not do,
or needs it done its own way, write a tool of the church's own. It sits in `tools/`
beside the kit's, a flow names it like any other, and an update never touches it.

This page is written for whoever writes the tool: a person who programs a little, or the
church's AI agent. [The tools](tools.md) lists what already exists; read it first, since a
setting on an existing tool is often all that is needed.

## What a tool is

A tool is a folder in `tools/`. The folder's name is the tool's name, so no two tools
share one. Inside it:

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

## Every tool does one of the kit's tasks

A tool does not invent its own job. It does one of the kit's tasks, and the task's
contract says what the tool is given and what it must hand back:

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

- **needs**: the tool is not run until the sermon has these.
- **uses when there**: handed to the tool when the sermon has them.
- **always gives**: what the tool is there to hand back. If it hands back nothing for one
  of these, the step is not done.
- **gives when found**: what it may also hand back.
- **changes**: pieces it takes and hands back altered, such as a levelled recording.

The kit checks everything a tool hands back against the contract, and saves nothing that
does not fit. [Pieces and tasks](tasks.md) has every contract and the exact shape of
every piece.

If no task fits what you need, the kit needs a new task, and tasks belong to the
project. [Open an issue](https://github.com/solafide-dev/sermon-kit/issues) and say what
the job is.

## A program: a worked example

A church that preaches through books has artwork for each series, and wants each
sermon's picture to be the one for its book. That is the task `make-a-slide`, done
another way. This tool was built and run exactly as shown.

`tools/slide-by-book/tool.toml`:

```toml
name = "slide-by-book"
task = "make-a-slide"
kind = "program"
title = "Use the picture for the book"
about = "The sermon's picture is the church's own picture for the book of the Bible it is preached from. The pictures are kept in resources/slide-by-book/ and named for the book: john.jpg, 1-corinthians.jpg."
best = "A church that preaches through books and has artwork for each series."
cost = "Free."
tested = "Yes: on this church's own sermons."

[settings.fallback]
about = "The picture for a sermon with no passage, or from a book with no picture of its own: a file's name in resources/slide-by-book/, without .jpg."
default = "default"

[[setup]]
what = "The fallback picture is in resources/slide-by-book/"
check = "file:default.jpg"
how = "Put a picture named default.jpg in resources/slide-by-book/."
```

`tools/slide-by-book/tool.py`:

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
uv run kit check                          # is the tool well formed?
uv run kit tool slide-by-book             # its settings in force, and its set-up
uv run kit use slide-by-book latest       # run it on the newest sermon, outside any flow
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
tool = "slide-by-book"
after = ["read"]
```

```sh
uv run kit flows write
```

## `tool.toml`, key by key

| Key | What it holds |
| --- | --- |
| `name` | The folder's name. Lower-case words joined by hyphens. |
| `task` | The task it does, by the name `uv run kit tasks` prints. |
| `kind` | `"program"`, `"agent"` or `"person"`. |
| `title` | A few words for lists and for the flow's picture. |
| `about` | What it does, in a sentence or two, for someone choosing between tools. |
| `best` | Where it works best. |
| `cost` | What it costs to run, in money and time. |
| `tested` | Whether it has been run for real, and on what. Be honest: the next reader relies on it. |
| `answer` | For an agent's tool: `"json"` (the default) or `"text"`, when the agent writes prose that the tool's code then reads. |
| `service` | For an agent's tool: `true` lets the church choose a language-model service to answer in the agent's place. The tool then also has the settings `answered_by` and `model`. |
| `place` | For a tool that posts: the name the place has in a sermon's record. |

`title`, `about`, `task` and `kind` are required. `best`, `cost` and `tested` are what a
church reads when it chooses, so fill them in.

**Settings.** Each is a table, `[settings.<name>]`:

| Key | What it holds |
| --- | --- |
| `about` | Required. What the setting is, in words the church can act on. |
| `default` | The value when the church gives none. Its kind (text, number, true or false, list) is the kind the church's value must be. |
| `required` | `true` when the tool cannot work until the church has filled it in. |
| `choices` | The only values allowed. |

The value in force is the tool's default, then `config/<tool>.toml`, then the flow step's
`with` ([Settings](settings.md)). The tool reads it as `job.settings["name"]`.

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

## What a program is given

A program's `tool.py` has one function. Which one depends on the task:

| The task works on | Function | Hands back |
| --- | --- | --- |
| One sermon (most tasks) | `run(job)` | A dictionary with a key for each piece. |
| Every sermon that is ready, at once (pushing, building) | `run_all(job)` | The same; usually `{}`. |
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

## A job for the agent

An agent's tool is a `tool.toml` and a `prompt.md`. The prompt is the description any
agent follows, so write it for an agent that has never seen the church: what to do, what
to use, the rules, and what to hand back.

In the prompt, `$name` is replaced by the setting of that name. `$church` is the
church's name, `$gives` the pieces asked for, and `$resources` the tool's folder in
`resources/`. Write `$$` for a dollar sign.

When the step comes up, the kit writes the job for the agent: the prompt with the
settings filled in, the exact shape of the answer, and the material (every piece the
task needs or uses that the sermon has). The agent writes its answer to a file, and the
kit checks it against the contract like any other tool's
([Working with an AI agent](ai-agents.md)).

Two optional functions in a `tool.py` beside the prompt change that:

- `prepare(job)` builds the job itself, and returns
  `{"instructions": text, "material": text}`, with `"image": (mime type, bytes)` when
  there is a picture to look at. `tools/write-posts/tool.py` is a short one.
- `finish(job, text)` reads an answer written as prose (`answer = "text"`) and returns
  the pieces. `tools/read-transcript/tool.py` does this.

### Another place to post

The commonest tool a church adds. The kit's posting tools are jobs for the agent, and
one for a new place is a copy with the names changed. This one was made and run as
shown.

1. Copy `tools/post-youtube/` to `tools/post-vimeo/`.
2. In its `tool.toml`, change `name` to `post-vimeo`, `place` and the default of
   `[settings.place]` to `vimeo`, and the title, the `about` and the `tested` line to say
   Vimeo. Take out any setting the place does not have.
3. In its `prompt.md`, say what posting to that place involves, and what comes back:
   under the place's name, an `id`, a `url` that begins `https://`, and `at`, the time it
   went up.
4. Write how this church posts there in `config/post-vimeo.toml`, as `how = "..."`.
5. Have the words written for the place: in the flow's `write-posts` step,
   `with = { places = ["youtube", "vimeo"] }`. A posting tool is given the wording for
   its own place, and waits until there is some.
6. Add the step to the flow, after the pause and whatever makes the video, and run
   `uv run kit flows write`.

Post one sermon as a trial and show the church before confirming `trial_post`
([Posting to places](publishing.md)).

## A program that posts, or sends the data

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
ready sermon at once, so the function is `run_all`. This skeleton was run with a stand-in
for `send`; the sending itself is yours to write and to prove:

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
included, and must be able to remove and rename a file, not only add one.
`tools/push-to-github/` is the kit's own, done with git.

Write the steps that made the key in `agent/setup.md`, and why the tool exists in
`agent/decisions.md` ([`agent/README.md`](../agent/README.md)).

## Before you rely on it

- `uv run kit check` reports a tool that is not well formed, in plain words
  (`tools/slide-by-book/tool.toml: fulfils a task 'make-a-picture' that is not in contracts/tasks/.`).
- `uv run kit tool NAME` shows the settings in force and each set-up item, done or to do.
- `uv run kit use NAME SERMON` runs it on one sermon outside any flow. Add
  `--setting value` to try a setting for that run.
- Run it on a real sermon, of the real size, before the flow depends on it. Then say so
  in `tested`.

Never change a tool that came with the kit: an update replaces it, and your change with
it. Copy it under a new name and change the copy.

## Giving a tool back to the kit

A tool that another church could use is welcome in the kit itself. So are fixes.

- The project is at
  [github.com/solafide-dev/sermon-kit](https://github.com/solafide-dev/sermon-kit). Open
  an issue to talk a change over, or a pull request with it.
- `uv sync`, then `uv run pytest` runs the tests, and `uv run kit check` checks the
  starter itself. A tool in the kit has a test in `tests/`.
- After changing a contract or any `tool.toml`, run `uv run kit reference`, which writes
  `docs/tasks.md` and `docs/tools.md` again, and `uv run kit flows write` for the example
  flows' pages.
- A new task or piece is a file in `contracts/`. Say in the pull request which churches'
  work it is for.
- Scripture text in the kit must be public domain or licensed for this use. Copyrighted
  translations such as the ESV are never stored, shown or processed.
- Add a line to `CHANGELOG.md` saying what changed and what a church has to do.
