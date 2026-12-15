# Flows

A flow is a church's job, written down: every step, the tool that does it, and what it
comes after. It is one file, `flows/<name>.toml`. An agent or a person reads it to know
what to do, and the kit reads it to check it, to run the steps that are programs, to say
what is next for each sermon, and to draw it.

A church can have several flows: one for each week's sermon, another for working through
old recordings. Each sermon is on one flow at a time.

For changing a flow or drafting a new one, read [Your own flow](your-own-flow.md) first.
This page is the reference.

## The file

```toml
title = "Website from what is already posted"
about = "The church already posts each sermon to a podcast. Every sermon there gets a transcript, a summary and topics, and a page on the website."
starts = "Whenever a new sermon has been posted, run `uv run kit go --start`."

[steps.import]
tool = "import-podcast"

[steps.fetch]
tool = "fetch-recording"
after = ["import"]

[steps.transcribe]
tool = "transcribe"
after = ["fetch"]

[steps.read]
tool = "read-transcript"
after = ["transcribe"]

[steps.publish]
tool = "push-to-github"
after = ["read"]
```

The file's name is the flow's name: lower-case words joined by hyphens, such as
`weekly.toml` or `old-recordings.toml`.

### At the top

| Key | What it is |
| --- | --- |
| `title` | Required. The flow's name in words. |
| `about` | What the flow is for, in a sentence or two. |
| `starts` | What starts it, and the command to run. This is a note for people and agents; the kit does not act on it. |
| `expects` | For a flow that sermons join part-way: the pieces a sermon already has when it joins, such as `["title", "date", "places"]`. |

### Each step

A step is a table named `[steps.<id>]`. The id is yours to choose: lower-case words joined
by hyphens. It is what you type in `uv run kit do SERMON <id>`.

| Key | What it is |
| --- | --- |
| `tool` | The tool that does the step, by name. `uv run kit tools` lists them. |
| `pause` | Instead of a tool: a sentence saying what a person looks at or decides. Everything after the step waits until someone runs `uv run kit pass`. |
| `after` | The steps this one waits for, by id. Leave it out for a step that can run at once. |
| `with` | Settings for the tool, for this step alone: `with = { places = ["youtube"] }`. See [Settings](settings.md). |
| `gives` | Only some of what the tool's task can give: `gives = ["bounds"]`. Leave it out to ask for everything. |
| `note` | Anything a reader should know about this step. It is printed on the flow's page. |

A step has either `tool` or `pause`, never both.

Steps whose `after` are all done can run in any order, or side by side. In the weekly
example, levelling and transcribing both come after the recording is taken in, and
neither waits for the other.

## The flow's page

```sh
uv run kit flows write
```

writes `flows/<name>.md` for each flow: a picture of it, and each step in words, with
what the step needs, what it gives and how it is set. It also writes `flows/README.md`,
the list of the church's flows. GitHub draws the picture when you open the page there.
Run it after any change to a flow, and never edit the pages by hand. `uv run kit check`
warns when a page no longer matches its flow.

In the picture, blue steps are done by code, yellow steps by the agent, and green steps
wait for a person.

## What the kit checks

`uv run kit flows` lists each flow with one of three words.

- **has problems:** the flow cannot be the job it says it is. The line under it says
  why. For example, a step's tool needs a piece that no earlier step gives:

  ```
  step 'video': make-video needs the picture (picture), and no step before it gives
  that. Tools that give it: grab-frame, import-podcast, import-youtube, slide-designed,
  slide-plain. Or list it in 'expects' if a sermon already has it when it joins.
  ```

  Other problems: a tool that does not exist, a step that comes after one that is not in
  the flow, steps that go round in a loop, a setting in `with` that the tool does not
  have.
- **needs set-up:** the flow is sound, and a tool in it is not ready on this machine: a
  program is not installed, or a setting only the church can give is empty. Each line
  says what is needed and how to do it.
- **ready.**

`uv run kit check` runs the same checks with everything else.

## How a sermon moves through a flow

A sermon's record notes the flow it is on and each step that has been done, with when
and by what. From that, the kit works out where every step stands:

| State | What it means |
| --- | --- |
| done | The step was done for this sermon. |
| skipped | The sermon already has what the step is for, so there is nothing to do. |
| ready | Everything it comes after is done, and it has what it needs. `next` shows the command. |
| later | It is waiting for an earlier step. |
| blocked | It cannot run: the sermon lacks a piece it needs, or its tool is not set up. The line says which. |

`uv run kit next` prints the steps that are ready, blocked or later, for every sermon
that has not finished its flow:

```
2026-03-08-the-good-shepherd  (flow: weekly)
  ready   read: Read the transcript (the agent)
            uv run kit do 2026-03-08-the-good-shepherd read
  later   slide: Make a plain slide (code), after read
  later   posts: Write the posts (the agent), after read
```

### Skipping

A step is skipped when the sermon already has what the step gives. A sermon that arrives
with a picture does not get a slide made; a sermon that already has a transcript is not
transcribed again. That is what lets one flow serve sermons that are missing different
things ([Fill the gaps](fill-the-gaps.md)).

Two finer points:

- When an earlier step of the same flow gives the same piece, the later step is there to
  improve on it, so it runs. A flow that grabs a frame and then makes a slide makes the
  slide.
- A step that only fetches or makes a working file (a recording, subtitles) is skipped
  when nothing after it still needs doing. Nothing downloads a recording for a sermon
  that already has its transcript.

### Starting

A flow whose first step is a tool that begins sermons (`take-in`, `import-podcast`,
`import-youtube`, `import-archive`) is started with that tool's own arguments:

```sh
uv run kit start weekly --file "C:\Recordings\2026-03-08.wav" --speaker "John Smith"
uv run kit start website --limit 5
uv run kit start archive --folder "D:\Sermons" --limit 10
```

`uv run kit tool NAME` shows what a starting tool takes. An import can be run again at
any time: it adds what is new and leaves the rest alone. `uv run kit go --start` runs
each flow's import and then every step a program can do.

**A church with more than one flow that begins sermons** should name the flow:
`uv run kit go --start --flow weekly`. Without `--flow`, every flow's starting step is
run. If one flow takes in Sunday's recording and posts it, and another imports from the
podcast that recording was posted to, the import can begin a second record for the same
sermon before the first has been posted. Keep the importing flow for the back catalogue
and give its import a `since` date, or leave it out of the weekly run.

A recording taken in with no title gets a stand-in id made from the date. When the
sermon gets its title, and before it is public, it takes its real id.

A flow with no starting step works on sermons that are already in the data. Put them on
it with `join`:

```sh
uv run kit join fill-gaps --missing transcript summary    # every sermon lacking either
uv run kit join fill-gaps 2019-04-21-he-is-risen          # one sermon
uv run kit join fill-gaps --all
```

Joining a flow takes a sermon off the flow it was on.

### Doing the steps

```sh
uv run kit go                      # every sermon, every step a program can do
uv run kit go latest               # one sermon
uv run kit go --flow weekly --limit 3
uv run kit do latest read          # one step
```

`go` keeps going until nothing more can run without an agent or a person, then lists what
is waiting. A step that fails is reported and left for next time, and the other sermons
carry on. A step that works on many sermons at once, such as pushing to GitHub, runs
once for all the sermons that are ready for it.

### Pauses

A pause holds everything after it. When the person has looked and said yes:

```sh
uv run kit pass latest approve --by "the pastor" --note "by email"
```

`--by` is who said yes, by role. If a step before the pause is done again afterwards
(the summary was rewritten), the pause has to be passed again.

### Doing a step again

```sh
uv run kit do latest read --again
```

does a finished step over. For an agent's step it writes the job afresh and waits for a
new answer. A piece a person gave is still not replaced.

### Finished stays finished

When every step is done or skipped, the sermon has finished its flow, and its record
notes when. From then on it stays finished.

That matters when a flow changes. If the church adds a step for posting to Facebook, the
step is for the sermons that come after. It does not reach back to every sermon that
went through the flow before, and nothing old is posted by surprise.

To put an older sermon through the newer steps, join it to the flow again:

```sh
uv run kit join weekly 2026-03-08-the-good-shepherd
```

It starts the flow afresh. Steps whose result it already has are skipped, so only what
is new is done; a pause has to be passed again.

A sermon still part-way through a flow when the flow changes takes up the flow as it now
is.

### Hidden sermons

A sermon marked hidden (`uv run kit set SERMON hidden true`) is left out of `go` and
`next`, and off the website.

## The examples

Six flows come with the kit, in `flows/examples/`. Each has a page with its picture.

| Example | Guide |
| --- | --- |
| `weekly` | [Automate the whole week](automate-the-week.md) |
| `website` | [A website from what you already post](website-from-posts.md) |
| `live-stream` | [A sermon video out of the live stream](from-a-live-stream.md) |
| `podcast-to-video` | [A podcast that posts video too](podcast-to-video.md) |
| `archive` | [Years of old recordings, put online](old-recordings.md) |
| `fill-gaps` | [Fill the gaps](fill-the-gaps.md) |

To use one, copy its `.toml` into `flows/`, change it to fit, and run
`uv run kit flows write`. The examples are the kit's own files and are replaced by an
update; the copy in `flows/` is the church's.
