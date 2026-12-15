# Your own flow

> "And so much more."

The six ways on the front page are starting points. A flow is a short file that lists
steps, and every step names a tool. Yours can take a piece from each example or be
something none of them is. This page shows how to change a flow, how to have the kit
draft one, and how to tell whether what you have will work.

[Flows](flows.md) is the reference for the file itself. [The tools](tools.md) lists
everything a step can name.

## Start from the nearest example

```sh
cp flows/examples/weekly.toml flows/sunday.toml
```

The file's name is the flow's name. The copy is the church's from then on: the examples
in `flows/examples/` are replaced when the kit is updated, and the files in `flows/` are
never touched.

After every change:

```sh
uv run kit flows          # is it sound, and is every tool in it set up?
uv run kit flows write    # write its page again, with the picture
```

Open `flows/sunday.md` on GitHub to see the picture. It is the quickest way to check
that the flow says what you meant, and to show it to someone who will never read the
file.

## Changing a flow

### Take a step out

Delete its table, and take its name out of every `after` that lists it. If something
later needed what it gave, `uv run kit flows` says so.

### Put a step in

Add a table. Give it an id, name the tool, and say what it comes after:

```toml
[steps.subtitles]
tool = "make-subtitles"
after = ["transcribe"]
```

Then add its id to the `after` of any step that should wait for it.

### Use a different tool for the same job

Two tools can do one task in different ways. Change the name:

```toml
[steps.slide]
tool = "slide-designed"      # was "slide-plain"
after = ["read"]
```

`uv run kit tasks` lists each task with the tools that do it.

### Set a tool differently for one step

```toml
[steps.read]
tool = "read-transcript"
after = ["transcribe"]
with = { whole_service = true, title_when_missing = "write" }
```

`with` changes the tool's settings for this step alone. The church's usual settings stay
in `config/` ([Settings](settings.md)).

### Add a pause for a person

A pause is a step with no tool. Write, in the church's own words, what the person looks
at or decides:

```toml
[steps.approve]
pause = "The pastor reads the summary and looks at the slide, and says they can go out."
after = ["read", "slide"]

[steps.youtube]
tool = "post-youtube"
after = ["approve", "video"]
```

Everything that comes after the pause waits until someone runs
`uv run kit pass SERMON approve --by "the pastor"`. Put a pause before anything the
public will see, at least until the church trusts the result. A flow can have several:
one to check where a recording was cut, another before posting.

### Do two things at once

Steps that do not list each other in `after` do not wait for each other. In the weekly
example, levelling and transcribing both come after `take-in`, and `go` does whichever
it reaches first.

### Leave a note

```toml
note = "The slide comes after the reading so that it shows the tidied title."
```

It is printed under the step on the flow's page. Use it for the reason behind a step, so
the next person does not undo it.

## Have the kit draft one

Say how a sermon begins and what you want to end with, and the kit works backwards: for
each thing wanted it finds a tool that gives it, then what that tool needs, until it
reaches the first step.

```sh
uv run kit plan sunday --from take-in --want summary video subtitles youtube website --approve
```

| Part | What to give |
| --- | --- |
| The name | What to call the flow. It is written to `flows/<name>.toml`. |
| `--from` | How a sermon begins: `take-in`, `import-podcast`, `import-youtube`, `import-archive`, or `existing` for sermons already in the data. |
| `--want` | What to end with. Pieces (`summary`, `picture`, `video`, `subtitles`, `transcript`), places (`youtube`, `podcast`, `facebook`), a tool's name, or `website`. |
| `--use` | Where more than one tool can give a piece, the one to use: `--use slide-designed`. |
| `--approve` | Add a pause for the church before anything is posted or pushed. |
| `--print` | Print the draft and write nothing. |

It prints what it chose and why:

```
note: For the picture, slide-plain was chosen. It could also come from: grab-frame,
slide-designed. To use another, add `--use NAME`. `uv run kit tool NAME` says what each
is best for.
```

What it writes is a first draft. Read its page, move steps, and put the pauses in the
church's own words.

## Will it work?

`uv run kit flows` answers in three parts ([Flows](flows.md), "What the kit checks"):

- **The flow is sound:** every tool exists, and every step has what it needs from the
  steps before it. If a step needs a picture and nothing before it gives one, the
  message names the step and lists the tools that could.
- **Every tool is set up here:** programs installed, the church's settings filled in.
- **What still has to be vouched for:** a trial post the church has seen, a push that
  works from this machine.

Then try it on one sermon before trusting it with a year of them. For a flow that posts,
set the posting tool's `visibility` to `"unlisted"` or `"private"` for the trial.

## When a flow changes under sermons that used it

- **A sermon that has finished stays finished.** A step you add is for sermons from now
  on. To put an older sermon through the new step, join it again:
  `uv run kit join sunday SERMON`. Steps whose result it already has are skipped.
- **A sermon part-way through takes up the flow as it now is.**
- **Renaming a step's id** makes the kit forget that sermons part-way through had done
  it. Choose ids once and keep them.

Record the change, and why, in `agent/decisions.md`.

## A sermon can change flows

`uv run kit join FLOW SERMON` moves a sermon to another flow, and what it already has
comes with it. A church might take recordings in on one flow each week and run its old
sermons through another.

## When no tool does what you need

A step can only name a tool that exists. If the church needs something the kit does not
do, or needs it done its own way (posting through a particular service, a slide made
with a particular program), make a tool of the church's own. It is a folder in
`custom/tools/` with a small file that says which task it does, and a step names it with
`custom-` in front. When the job is one the kit has no task for at all (filing the
recording in the church's archive, emailing the preacher the transcript), the church
makes the task too. [Make your own](custom.md) shows how.

## Running it

A flow says what is done, not when. Starting it is up to the church: an agent that
checks for a recording, a person who runs one command on Sunday afternoon, or a timer.
[Running it on a schedule](on-a-schedule.md) has the ways we know.
