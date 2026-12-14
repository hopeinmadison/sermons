# Working with an AI agent

The kit is made to be worked by an AI agent. The agent runs the tools, writes the
summaries itself with no API key, and tells you when something about a sermon looks
wrong. [Ways to run it](setups.md) compares this with the other setups. To have an agent
set everything up with you from nothing, begin at [Start here](start.md).

## Two kinds of agent

- **A coding agent on your own computer,** such as Claude Code, opened in your copy of
  the repository. You start it when there is work. This is tested and is what we
  recommend for a back catalogue.
- **An agent with its own computer,** such as Meta's Muse or xAI's GrokBot, which can do the
  week's work without you starting it. This is being tested; watch the first few weeks.

Both follow the same instructions and run the same commands.

## What the agent needs

- **Your copy of the repository,** and a way to send changes to it: permission to push,
  or a GitHub connector you have allowed on that one repository.
- **git and [uv](https://docs.astral.sh/uv/)** on its computer. The agent can install the
  rest by following "Set up" in [Your existing sermons](backfill.md).
- **To read `AGENTS.md`** at the top of the repository every session. Most agents do this
  by themselves. It holds the rules: what the agent may change, what it must never do,
  and when to stop and ask a person.

If your sermons come from YouTube, an agent whose computer is in a data centre may be
refused by YouTube, as GitHub is ([Where your sermons come from](sources.md)). An agent on
your own computer is not.

## Settings

```toml
[weekly]
run_by = "agent"             # leave as "actions" if GitHub will do the weekly work

[inference]
provider = "agent"
model = "the agent's name"   # only a label saved with each summary
```

With `run_by = "agent"`, GitHub's schedule does nothing. GitHub still checks the data and
rebuilds the site whenever the agent pushes.

## What to ask it

The agent finds its own way from `AGENTS.md` and these guides. Plain requests work:

| You want | Ask |
| --- | --- |
| The whole set-up | "Set up Sermon Kit for our church. Follow docs/getting-started.md and ask me for anything you need." |
| A back catalogue | "Follow docs/backfill.md to transcribe and summarize our existing sermons. Try three first and show me." |
| This week's sermon | "Add this week's sermon. Tell me what you added and anything that looked wrong." |
| A correction | "The speaker on last Sunday's sermon is wrong; it was John Smith." |
| A new look | "Make the site match our church website's colours. Follow docs/website.md." |

## What the agent keeps in your repository

An agent's memory does not last, and you may change agents. So the agent writes what it
knows about your church's work into the `agent/` folder of your repository, and reads it
at the start of each session:

| File | What it holds |
| --- | --- |
| `agent/flow.md` | How your sermons are handled, step by step. |
| `agent/decisions.md` | What was decided about the work, why, and who decided. |
| `agent/hurdles.md` | Every snag the agent has hit, and the way round it. |
| `agent/setup.md` | What the work depends on outside the repository (accounts, connections, programs), and how to put each back. |
| `agent/tools/` | Any tool the agent wrote for your church. |
| `agent/log/` | One file for each run: what was done, how long each step took, what was posted where, and what went wrong. |

A new agent can carry on from that folder, and so can the same one if it ever has to be
set up again. When something goes wrong, you can read what
happened, and so can anyone you ask for help.

**Your repository is public, so this folder is too.** The agent is told never to write a
password, a sign-in code, an email address, a phone number or a link to a private folder
there, and the check that runs before every push stops on the obvious ones. Read the
folder yourself now and then. If something private does get pushed, change that password
or code; deleting the file does not remove it from the repository's history.

`agent/README.md` in your repository has the format of each file.

## What the agent does each week

```sh
git pull
cd tools/sermon-index
uv run python -m sermons.sync          # new sermons from the feed or playlist
uv run python -m sermons.transcribe
uv run python -m sermons.summarize     # writes a prompt for each new sermon to .agent/ and stops
```

It answers each `.prompt.md` file in `.agent/` (at the top of the repository) by writing a
`.response.md` file beside it, holding the answer and nothing else. Then:

```sh
uv run python -m sermons.summarize     # reads the answers
uv run python -m sermons.check         # must report 0 errors before anything is pushed
cd ../..
git add data agent
git commit -m "Add this week's sermon"
git push
```

Some agents cannot `git push` and send files through a GitHub connector instead. That
works too: send every new or changed file under `data/` and `agent/`, and nothing else. A
week's sermon is three small text files and the run's log.

## Keeping the agent's cost down

- The tools do the gathering, transcribing, checking and building. The agent's own effort
  goes on one thing per sermon: reading the transcript and writing the summary.
- Every step does only missing work. An agent asked twice does not redo anything.
- For a long back catalogue, have the agent work through the prompts in batches, and try
  a few first before the rest.

## Going back

Set `run_by = "actions"` and `provider = "gemini"`, and add a `GEMINI_API_KEY` secret
([Getting started](getting-started.md)). Nothing in `data/` changes.

## Posting a sermon everywhere

An agent with its own computer and browser can take one recording and post it to YouTube,
Spotify and Facebook, with descriptions written from the sermon, then add it to the
website. [Posting a sermon everywhere](publishing.md) is the guide. It has been run once.
