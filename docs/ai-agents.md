# Working with an AI agent

The kit is designed for an AI agent to run. This page says which work needs one, what
kind suits which church, what to tell it, and exactly how an agent does one of the
kit's jobs.

## Which work needs an agent

| Work | Needs |
| --- | --- |
| Levelling, cutting, transcribing, slides, videos, subtitles, checking the data, building the website | Nothing but a computer. These are programs. |
| Reading a transcript (summary, topics, passage, title), writing posts, reading a title off a slide | A language model: the agent itself, or a free Gemini key with no agent at all. |
| Posting to YouTube, a podcast host or Facebook | An agent with a signed-in connection or browser, or a person doing it by hand. |
| A slide with its own artwork | An agent that can make pictures. |
| Setting the whole thing up for someone who is not technical | An agent with its own computer and browser. |

So an agent is not required to run Sermon Kit. A person can run every command, and a
schedule can run the ones that are programs. An agent is the easiest way to do the steps
that take judgement or a signed-in account, and it is the only way most people will
want to do the set-up.

## Two kinds of agent

**A coding agent on your own computer.** You open the church's folder in it and ask it
to do the work. It uses your machine, your files and your connection, so it can
transcribe on your graphics card and download from YouTube. It works when you ask.

**An agent with its own computer,** such as Meta's Muse or xAI's GrokBot. It has a
machine, a browser and often an email address of its own, and it can work when nobody is
there. It is the kind that can take over a church's whole week, and the kind
[Start here](start.md) is written for. Each has its quirks, which we write down:
[Notes for Meta's Muse](with-muse.md), [Notes for xAI's GrokBot](with-grokbot.md).

## What to tell it

Everything an agent needs is in the repository. Point it there:

> Read `AGENTS.md` at the top of this repository and follow it. Then run
> `uv run kit next` and do the steps that are yours.

`AGENTS.md` tells it what the repository is, what it may change, the rules it must keep,
and when to stop and ask a person. Each flow's page in `flows/` tells it the job.

Useful things to ask of it:

- "Do this week's sermon. The recording is at ..."
- "The speaker on last Sunday's sermon is wrong. It was Daniel Okafor."
- "We want to start posting to Facebook as well. Change the flow and show me its page."
- "Tell me what you checked and what you did not."

## How an agent does one of the kit's jobs

Some tools are the agent's. The kit never calls the agent; the agent calls the kit, in
three moves.

**1. Ask for the job.**

```sh
uv run kit do latest posts
```

```
  this one is the agent's. The job is written in work/2026-03-08-the-good-shepherd/posts/job.md
Waiting.
```

**2. Do it.** The job file says what to do, gives the material to do it with, and gives
the exact shape of the answer:

```markdown
# Write the posts: The Good Shepherd

Write your answer, and nothing else, to the file `answer.json` in this folder. Then run
`uv run kit do 2026-03-08-the-good-shepherd posts` so the kit can check it and save it.

## What to do

Write what Grace Community Church posts with this sermon, once for each of these
places: youtube, facebook.
...

## What to hand back

A JSON object with these keys. Use `null` for anything you could not find or do; never
guess.

- `wording`: The title and words to post in each place, written from the transcript.
...

## The material

### Title

The Good Shepherd
...
```

The agent writes its answer beside the job:

```json
{
 "wording": {
  "youtube": {"title": "The Good Shepherd | John 10:1-18", "words": "In this sermon ..."},
  "facebook": {"title": "The Good Shepherd | John 10:1-18", "words": "This Sunday ..."}
 }
}
```

**3. Hand it in.** The same command again:

```sh
uv run kit do latest posts
```

```
  wording: saved
Done.
```

The kit checks the answer against the task's contract before anything is saved. An
answer that does not fit is refused, with the reason, and nothing is written:

```
  'summary' is not something 'Write the posts' gives. It gives: wording.
Refused: the answer does not fit the task's contract. Nothing was saved.
```

Correct the answer and run the command again.

### What an agent must keep to

- **Do the job the job describes.** The description belongs to the tool, and it is the
  same for every agent, so the church gets the same kind of summary whoever writes it.
  Do not add to it, improve on it, or ask the person how they would like it done.
- **Never guess.** What cannot be found is `null`. The kit treats that as "not found" and
  leaves the piece for another step or a person. For the one thing a step is there to
  give (a summary, from the reading step), `null` means the step is not done; say what
  stopped you.
- **Use only the material.** A summary or a post adds nothing the preacher did not say.
- **Some jobs ask for text, not JSON.** The reading step asks for `answer.md` in a
  written form the job sets out. The job always names the file.
- **Some jobs hand back a file.** A slide is saved as a picture, and the answer gives
  its path.
- **A job with nothing to hand back** is finished with
  `uv run kit do SERMON STEP --done`.

### What the record keeps

Every piece an agent gives is noted in the sermon's record as given by an agent, with
the tool and the time. Set `model` in the tool's settings to have the agent's model name
saved as well:

```toml
# config/read-transcript.toml
model = "the agent's model name"
```

`uv run kit show SERMON` shows who gave each piece.

## With no agent: Gemini

`read-transcript`, `write-posts` and `read-picture` can be answered by Google's Gemini,
which the kit calls itself. The same job goes to it and the same checks are made on the
answer.

```toml
# config/read-transcript.toml
answered_by = "gemini"
```

It needs a free key ([Settings](settings.md), "Keys"). With it, those steps become ones
a program can do, and `uv run kit go` runs them with nobody there.

An agent can use this too, to save its own effort on long transcripts. That is the
church's choice; write it in `agent/decisions.md`.

## What an agent writes down

An agent working for a church keeps what it learns in `agent/` in the repository:
decisions, snags and the way round them, what the work depends on outside the
repository, and a log of each run. How the work is done is not written there; it is the
flow. `agent/README.md` has the formats, and the reason is simple: the church must be
able to change agents, and anyone helping must be able to see what was done.

## Where it stands

- Reading a transcript, writing posts and reading a slide have each been done both ways
  on a real sermon: by an agent answering the job, and by Gemini.
- The earlier version of the kit had about 410 sermons summarized by a coding agent on a
  home computer, and 55 whole services by an agent with its own machine.
- An agent with its own computer has not yet run a whole week on this version by
  itself.
