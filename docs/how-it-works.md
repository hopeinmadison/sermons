# How it fits together

Sermon Kit is four ideas, each built on the one before: **pieces**, **tasks**, **tools**
and **flows**. Together they make and keep a church's sermon data. **Products** are what
is then made from that data for people to use, and the sermon website is the first.
This page explains them, says who does which work, and lists the commands.

## The sermon's data is the heart

Everything else in the kit exists to fill in, check or use one thing: what the church
knows about each sermon.

Each sermon has a **record**, a small file in `data/sermons/`. It holds the sermon's
title, date, speaker and passage, its summary and topics, where it is posted, and so on.
Each of those is a **piece**. A piece has one fixed shape, so every tool and every agent
reads and writes it the same way. Larger pieces have a file of their own that the record
points to: the transcript in `data/transcripts/`, the picture in `data/pictures/`.
Recordings and videos are too large for a repository, so they stay in `work/` on the
machine doing the work and are never pushed.

Beside each piece, the record notes **what filled it**: a person, a tool, or an agent
(and which model). Three rules follow from that, and they hold everywhere:

- **Nothing is guessed.** A piece a tool cannot find is left empty, and the sermon waits
  for another tool or a person.
- **A person's word stands.** If a person gave a sermon its title, no tool replaces it.
- **Everything handed back is checked** against the piece's shape before it is saved. An
  answer that does not fit is refused, with the reason.

[Pieces and tasks](tasks.md) lists every piece. [The data format](data-format.md) shows
a whole record.

## A task is one job, with a contract

A **task** is one job done on a sermon: "transcribe", "level the audio", "make a slide",
"post to a place". Its **contract** says:

- what it **needs** before it can run (transcribing needs a recording);
- what it **uses** when the sermon has it (transcribing uses the speaker's name as a
  hint);
- what it **gives** (a transcript), and what it gives only when it is there to be found
  (reading a transcript always gives a summary, and gives a passage when the sermon is
  preached from one);
- what it **changes** (levelling changes the recording).

A task says nothing about how the job is done. That is a tool's business.

## A tool does a task

A **tool** is a folder in `tools/`. It names the task it does, and it is one of three
kinds:

| Kind | Who does the work | Examples |
| --- | --- | --- |
| A program | Code. It runs with nobody there. | `transcribe`, `level-audio`, `slide-plain`, `make-video` |
| The agent's | The agent running the kit, following the tool's written description. For a few of these the kit can ask Google's Gemini instead, so that no agent is needed. | `read-transcript`, `write-posts`, `post-youtube`, `slide-designed` |
| A person's | Someone hands something over. | `take-in` (a recording) |

More than one tool can do the same task. `slide-plain` draws the same clean layout every
week with no set-up. `slide-designed` has the agent make each slide in a style the church
has agreed with it. Both do "make a slide"; a church's flow names the one it wants.

Every tool says where it works best, what it costs, the
settings it has, and the set-up it needs before it can run. Set-up can be a program to
install, a setting only the church can give, or a conversation to have (a church's
design language for slides). [The tools](tools.md) lists all of them.

A tool's settings have defaults. A church changes one in `config/<tool>.toml`, and a
single step of a flow can change it again for that step alone. What an agent is asked
can be shaped the same way. [Settings](settings.md) explains.

## A flow puts tools in order

A **flow** is a file in `flows/`, such as `flows/weekly.toml`. Each step names the tool
that does it and the steps it comes after:

```toml
[steps.transcribe]
tool = "transcribe"
after = ["take-in"]

[steps.read]
tool = "read-transcript"
after = ["transcribe"]

[steps.approve]
pause = "Someone from the church looks at the title, the summary and the slide, and says they can go out."
after = ["read", "slide"]
```

Steps that do not depend on each other can be done at the same time, and a step can wait
for several others. A **pause** is a step with no tool: it holds everything after it
until a person says yes.

The flow is the church's actual job. An agent reads it and follows it. A program reads
it with no thinking at all: to check that every step has what it needs, to say what is
next for a sermon, to run the steps that are programs, and to draw the picture on the
flow's page. [Flows](flows.md) has every detail, and six examples come with the kit in
`flows/examples/`.

## A product is made from the data

Tools change a sermon's data: they fill pieces in and put them right. A **product** only
reads it. It takes every sermon's record and makes something for people to use, and it
never writes to a record. So a product is not a step of any flow. It is built whenever
the data has changed.

The kit comes with one product, the
[Sermon Indexer](../products/sermon-index/README.md): the church's sermon website, with
a page for every sermon that has a title, a date and somewhere to play, and search
across every transcript. It lives in `products/sermon-index/`, and it has guides of its
own, because a church may want the website and little else.

Products ship inside the kit for a reason. A product depends on the exact shape of the
data, and the data's shape is the kit's to define. Shipping them together means the
website a church has always fits the data its tools make, and one update moves both.

GitHub builds and publishes the website each time the church's repository changes: the
last step of most flows is `push-to-github`, which sends the new data, and a few minutes
later the page is live
([Putting it online](../products/sermon-index/docs/online.md)).

Other people's products, such as YouTube and a podcast host, are different again. The
kit posts to them with tools, and notes on the sermon's record where each post is.

## What a church makes for itself

The kit's pieces, tasks, tools and product cover the usual work, and no kit covers every
church. A church makes its own in the folder `custom/`, in the same formats as the
kit's:

| In `custom/` | What it is |
| --- | --- |
| `pieces/` | A piece of sermon data of the church's own, held to its shape like any other. |
| `tasks/` | A job the kit has no task for. |
| `tools/` | A tool: for one of the kit's tasks, done the church's way, or for a task of its own. |
| `checks/` | A rule of the church's own that every sermon is held to before the website is published. |
| `products/` | Something else made from the data. |

Each is called with `custom-` in front of its name (`custom-slide-by-book`), so it can
never be mistaken for, or replaced by, something that comes with the kit. An update
leaves `custom/` alone. What proves useful in one church's `custom/` can later become
part of the kit, under a plain name, for every church.
[Make your own](custom.md) shows how each is made.

## Who starts it, and who does what

**Nothing in the kit runs by itself.** There is no timer in it and nothing that calls an
agent. Whoever is there calls the kit: an agent, a person at a keyboard, or a schedule.

Two commands do nearly all of it:

- `uv run kit go` does every step that a program can do, for every sermon that is not
  finished, and then says what is left.
- `uv run kit next` says what is waiting, and for whom: the agent, or a person.

When a step is the agent's, the agent asks for the job (`uv run kit do SERMON STEP`),
does it, writes its answer to a file, and runs the same command again so the kit can
check the answer and save it. [Working with an AI agent](ai-agents.md) shows one from
start to finish.

So a church can run the same flow in different ways:

| Who runs it | What happens |
| --- | --- |
| An agent with its own computer | It runs `go`, does its own steps, asks a person at the pauses, and carries on. Nobody else touches anything. |
| A person with a coding agent | The person starts it; the agent does the thinking steps. |
| A person alone | They run `go`. With `answered_by = "gemini"` set on the thinking tools, a free Gemini key does those steps, so only posting is left to do by hand. |
| A schedule | A timer runs `go --start`. With Gemini doing the thinking steps, a flow with no posting in it finishes with nobody there. See [Running it on a schedule](on-a-schedule.md). |

An agent is not required to manage the kit. It is the easiest way to do the steps that
need judgement or a signed-in browser, and for someone who is not technical it is the
easiest way to do all of it.

## The commands

Run them from the top of the church's folder.

| Command | What it does |
| --- | --- |
| `uv run kit check` | Checks the settings, the data, the tools, the flows and everything in `custom/`, and holds every sermon to the church's own checks. Changes nothing. |
| `uv run kit build` | Builds the website, and any product of the church's own, into `dist/`. `--no-pagefind` skips the search index for a quick look. `uv run kit build NAME` builds one product. |
| `uv run kit flows` | Lists the church's flows and whether each is ready to run. |
| `uv run kit flows write` | Writes each flow's page, and `flows/README.md`. |
| `uv run kit start FLOW --name value` | Begins sermons on a flow: takes in a recording, or imports from a feed, a playlist or a folder. |
| `uv run kit next [SERMON]` | What is next, and who does it. |
| `uv run kit go [SERMON...]` | Does every next step that a program can do. `--start` first looks for new sermons, on every flow or on the one named with `--flow`; `--limit N` works on the newest N. |
| `uv run kit do SERMON STEP` | Does one step. For an agent's step: writes the job, or takes the answer. `--again` does a finished step over. |
| `uv run kit pass SERMON STEP --by WHO` | Records that a pause has happened, and who said yes. |
| `uv run kit set SERMON PIECE VALUE` | A person's word for one piece of a sermon. |
| `uv run kit unset SERMON PIECE` | Takes a piece off a sermon, so that a tool can fill it again. |
| `uv run kit show SERMON` | Everything a sermon has, what filled each piece, and where it is in its flow. |
| `uv run kit join FLOW SERMON...` | Puts sermons that already exist on a flow. `--missing PIECE...` picks every sermon that lacks a piece. |
| `uv run kit use TOOL SERMON` | Runs one tool on one sermon, outside any flow. |
| `uv run kit tools` | Every tool, the kit's and the church's own, and whether it is set up here. |
| `uv run kit tool NAME` | One tool or product: what it does, its settings in force, and its set-up. For a tool an agent does, `--prompt` prints what the agent is asked. |
| `uv run kit products` | Every product. |
| `uv run kit tasks`, `uv run kit pieces` | The contracts, the kit's and the church's own. |
| `uv run kit checks` | The church's own checks. |
| `uv run kit plan NAME --from START --want GOAL...` | Drafts a flow from what the church wants to end with. |
| `uv run kit migrate` | Brings a church from an earlier layout to this one. |

`SERMON` is a sermon's id (`2026-03-08-the-good-shepherd`), any part of it that no other
sermon shares (`good-shepherd`), or `latest`.

## Where everything is

| Path | What it is |
| --- | --- |
| `church.toml` | Who the church is, and how its pages and pictures look. |
| `config/<tool>.toml` | The church's settings for one tool or product. |
| `config/<tool>.prompt.md` | A prompt of the church's own for a tool an agent does, when it has one. |
| `flows/<name>.toml` | A flow. `flows/<name>.md` is its page, written by the kit. |
| `data/sermons/<id>.json` | A sermon's record. |
| `data/transcripts/<id>.json` | Its transcript. |
| `data/pictures/<id>.jpg` | Its picture. |
| `data/topics.json` | The church's list of topics. |
| `resources/<tool>/` | Files a tool's settings point at. |
| `branding/` | The church's logo, icons and styling for the website. |
| `custom/` | What the church has made for itself: pieces, tasks, tools, checks and products. |
| `work/<id>/` | A sermon's recording and working files. Never pushed. |
| `agent/` | What the church's agent has learned and decided. |
| `tools/<name>/` | One of the kit's tools: `tool.toml`, and its code or its description. |
| `products/<name>/` | One of the kit's products: the website is `products/sermon-index/`. |
| `contracts/` | The shape of every piece of the kit's, and every task's contract. |
