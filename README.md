# Sermon Kit

A free kit for everything a church does with a sermon once it has been preached: take in
the recording, level the sound, transcribe it, summarize it, make a slide and a video,
post it where the church posts, and build a searchable website of every sermon the
church has.

It is designed for an AI agent to run. It runs just as well from a person's keyboard or
a schedule, and it works for one part of the week or all of it. Everything about a sermon
is kept as plain files in a repository the church owns.

Sermon Kit is a free product of [solafide.dev](https://solafide.dev). It makes and keeps
a church's sermon data, and it ships with the products that are made from that data.
The first is the **[Sermon Indexer](products/sermon-index/README.md)**, the sermon
website, which has guides of its own.

## Who is this for?

### "I want to automate every part of my weekly sermon publishing."

Someone hands over Sunday's recording, and that is all they do. It is levelled,
transcribed and summarized; a slide, a video, subtitles and the words for each post are
made; someone from the church says yes; and it goes up everywhere the church posts and
onto the sermon website.

Read [Automate the whole week](docs/automate-the-week.md).

### "I already post my sermons, and want the website and the other tools."

Keep posting the way you do now. Each sermon on your podcast or your YouTube playlist
gets a transcript, a summary and topics, and a page on a website where people can search
every word your church has preached.

Read [A website from what you already post](docs/website-from-posts.md). If the website
is all you are after, start at the [Sermon Indexer](products/sermon-index/README.md).

### "We live stream, and I want a clean sermon video out of the stream."

The sermon is found inside the stream of the whole service, cut out, levelled, and posted
as a video of its own with a slide and subtitles. The stream can then be hidden.

Read [A sermon video out of the live stream](docs/from-a-live-stream.md).

### "I have a podcast, and want to start posting video too."

Each episode gets a slide, becomes a video with subtitles, and is posted to YouTube as
well. The podcast carries on as it is.

Read [A podcast that posts video too](docs/podcast-to-video.md).

### "I have years of old recordings I want online."

A folder of recordings on a disk becomes sermons with transcripts, summaries, slides and
videos, posted and searchable, a batch at a time.

Read [Years of old recordings, put online](docs/old-recordings.md).

### "My sermons are already here, but some are missing transcripts, summaries or pictures."

Each sermon gets only what it lacks. Nothing that is already there is done again.

Read [Fill the gaps](docs/fill-the-gaps.md).

### And so much more.

Those six are starting points, not a menu. Each is a short file that lists steps, and
every step names a tool. Take a step out, put one in, add a pause for a person, or tell
the kit what you want to end with and have it draft the steps for you.

Read [Your own flow](docs/your-own-flow.md).

And when the kit has no tool for something your church does, your church or its agent
makes one, in the kit's own formats: a tool, a job, something new to keep about each
sermon, a rule every sermon must pass.

Read [Make your own](docs/custom.md).

**[Just take me to the documentation.](#the-documentation)**

## How it works, in a minute

- **The sermon's data is the heart of it.** Each sermon has one small file that holds
  everything known about it: its title, date, speaker and passage, its summary and
  topics, where it is posted, and a note of what filled in each of those.
- **A task is one job done on a sermon,** such as "transcribe" or "make a slide". Each
  task has a contract: what it needs before it can run, and what it hands back.
- **A tool does a task.** Some tools are programs. Some are jobs for the agent, written
  out so that any agent does them the same way. Some are a person handing something
  over. Two tools can do the same task in different ways, and a church picks one.
- **A flow puts tools in order.** It is one file a person can read and a program can
  follow, and the kit draws a picture of it. A flow is the church's actual job, not a
  description of one.
- **A product is made from the data.** Tools change a sermon's data; a product only
  reads it, and makes something for people to use. The website is a product.
- **A church makes its own.** Pieces, tasks, tools and checks of the church's own live
  in `custom/`, beside the kit's and in the same formats.

Nothing in the kit runs by itself. An agent, a person or a schedule runs
`uv run kit go`, which does every step a program can do, and `uv run kit next`, which
says what is waiting and for whom. [How it fits together](docs/how-it-works.md) has the
whole picture.

## The documentation

The same guides are published at
[solafide.dev/sermon-kit](https://solafide.dev/sermon-kit/). The website's guides are
the [Sermon Indexer's](products/sermon-index/README.md), published at
[solafide.dev/sermon-indexer](https://solafide.dev/sermon-indexer/).

### Ways to use it

| Guide | What it covers |
| --- | --- |
| [Automate the whole week](docs/automate-the-week.md) | One recording handed over; everything else done, approved and posted. |
| [A website from what you already post](docs/website-from-posts.md) | A searchable sermon website from a podcast feed or a YouTube playlist, with nothing about your posting changed. |
| [A sermon video out of the live stream](docs/from-a-live-stream.md) | Finding the sermon in a stream of the whole service, cutting it out and posting it by itself. |
| [A podcast that posts video too](docs/podcast-to-video.md) | A slide and a video for each podcast episode, posted to YouTube. |
| [Years of old recordings, put online](docs/old-recordings.md) | A folder of old recordings turned into posted, searchable sermons. |
| [Fill the gaps](docs/fill-the-gaps.md) | Giving sermons that are already in the data the transcript, summary or picture they lack. |
| [Your own flow](docs/your-own-flow.md) | Changing a flow, drafting one from what you want to end with, and adding pauses for people. |

### Setting up

| Guide | What it covers |
| --- | --- |
| [Start here](docs/start.md) | One message to give an AI agent, and the whole set-up procedure the agent follows with you. No technical knowledge needed. |
| [Notes for Meta's Muse](docs/with-muse.md) | For the agent: what we have found running the kit with Muse. |
| [Notes for xAI's GrokBot](docs/with-grokbot.md) | For the agent: what we have found running the kit with GrokBot. |
| [Set up by yourself](docs/by-yourself.md) | The same set-up done by hand, for someone at home with a terminal. |

### How it works

| Guide | What it covers |
| --- | --- |
| [How it fits together](docs/how-it-works.md) | Pieces, tasks, tools, flows and products, who does which work, and the commands. |
| [Flows](docs/flows.md) | The flow file, every key in it, and how a sermon moves through one. |
| [Pieces and tasks](docs/tasks.md) | Every piece of sermon data and every task's contract. |
| [The tools](docs/tools.md) | Every tool: what it does, where it works best, what it costs, its settings and its set-up. |
| [Settings](docs/settings.md) | `church.toml`, each tool's settings in `config/`, shaping what an agent is asked, files in `resources/`, and keys. |
| [The data format](docs/data-format.md) | The sermon files, for anyone writing a tool or an agent that reads or adds to them. |
| [Posting to places](docs/publishing.md) | How an agent posts to YouTube, a podcast and Facebook, approval by email, and what we found at each site. |
| [Working with an AI agent](docs/ai-agents.md) | Which work needs an agent, how an agent does one of the kit's jobs, and what to ask of it. |
| [Running it on a schedule](docs/on-a-schedule.md) | Starting the work with GitHub, a scheduler on your own computer, or an agent's own schedule. |
| [Fixing things](docs/fixing-things.md) | Correcting a title, speaker, passage, summary or transcript; hiding a sermon; doing a step again; topics. |
| [Make your own](docs/custom.md) | Pieces of sermon data, tasks, tools, checks and products of the church's own, for what the kit does not do or does differently from how your church needs it. |
| [Updating](docs/updating.md) | Picking up a newer version of the kit, and moving a church from an earlier layout. |

## What is in your copy

A church forks this repository. Its copy holds:

| Path | What it is |
| --- | --- |
| `church.toml` | Who the church is, and how its pages and pictures look. |
| `config/` | The church's settings for each tool, one small file a tool. |
| `flows/` | The church's flows, and the examples that come with the kit. |
| `data/` | The sermons: one record each, with transcripts and pictures beside them. |
| `resources/` | Files a tool's settings point at, such as a slide background or a font. |
| `branding/` | The church's logo, icons and any styling of its own for the website. |
| `agent/` | What the church's AI agent has learned and decided, so another agent can take over. |
| `custom/` | What the church has made for itself: pieces, tasks, tools, checks and products. |
| `tools/` | The kit's tools. |
| `products/` | What is made from the sermon data. The website is `products/sermon-index/`. |
| `contracts/`, `kit/` | The contracts and the code that reads them. A church does not change these, or `tools/` and `products/`. |
| `docs/` | These guides. |
| `AGENTS.md` | Standing instructions for an AI agent working in the repository. |
| `CHANGELOG.md` | What changed in each version, and what to do when updating. |

Recordings are never kept in the repository. They stay in `work/` on the machine doing
the work, and play from wherever the church posted them.

## What it costs

The kit is free, and it is built so that what surrounds it costs as little as possible.

- **Programs do the mechanical work.** Levelling, cutting, transcribing, drawing a slide,
  making a video, checking the data and building the website are ordinary programs that
  run on a computer the church already has.
- **A language model is used only where judgement is needed:** reading a sermon to
  summarize it, writing the words for a post. The agent running the kit does that
  itself, or the kit asks Google's Gemini on its free tier.
- **Work is never done twice.** A step whose result is already there is skipped.
- **Hosting is free.** The website is plain files on GitHub Pages. There is no server
  and no database.

## Scripture text

The website shows passages from the [Berean Standard Bible](https://berean.bible), which
is in the public domain. The King James Version and the American Standard Version are
included too, and any Bible a church has the right to publish can be added in the same
format. A link out to another
translation's own website is a setting. Copyrighted translations such as the ESV are not
stored, shown or processed.

## For developers

`uv sync`, then `uv run pytest` runs the tests and `uv run kit check` checks the starter
itself. The contracts are in `contracts/`, the code that reads them in `kit/`, each tool
in its own folder in `tools/`, and each product in `products/`.
[Make your own](docs/custom.md) says how each is made. If something does not work as a guide says, please
[open an issue](https://github.com/solafide-dev/sermon-kit/issues).

## Licence

MIT. See [LICENSE](LICENSE). Made by [solafide.dev](https://solafide.dev).
