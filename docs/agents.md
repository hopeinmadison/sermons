# Running it with an AI agent

An AI agent with its own computer can do the weekly work in place of GitHub's schedule,
write the summaries itself, and tell you when something about a sermon looks wrong. This
suits a church that already uses such an agent, or has no Gemini key.

This path is new. The commands have been run by hand on live sites, but no agent has yet
done a whole week by itself. Watch the first few.

## What the agent needs

- **Its own copy of your repository**, and permission to push to it.
- **git and [uv](https://docs.astral.sh/uv/)** on its computer, with the one-time set-up
  in [Your existing sermons](backfill.md).
- **To read `AGENTS.md`** at the top of the repository every session. It holds the rules:
  what it may change, what it must never do, and when to stop and ask a person.

If your sermons come from YouTube, the agent's computer is probably in a data centre, and
YouTube may refuse it as it refuses GitHub ([Where your sermons come from](sources.md)). A
podcast feed has no such limit.

## Turn it on

```toml
[weekly]
run_by = "agent"

[inference]
provider = "agent"
model = "the agent's name"   # only a label saved with each summary
```

GitHub's schedule then does nothing. GitHub still checks the data and rebuilds the site
whenever the agent pushes.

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
git add data
git commit -m "Add this week's sermon"
git push
```

## What to tell the agent

Something like:

> Each week, after our sermon is posted, follow "What the agent does each week" in
> `docs/agents.md`. Read `AGENTS.md` first. Tell me what you added, and anything about the
> sermon that looked wrong.

## Going back

Set `run_by = "actions"` and `provider = "gemini"`, and add a `GEMINI_API_KEY` secret
([Getting started](getting-started.md)). Nothing in `data/` changes.

## Planned

A guide for an agent that takes one recording dropped in a shared folder and publishes it
to YouTube, Spotify and Facebook, with descriptions written from the sermon. The sermon
files already have a place to record that work
([The data format](data-format.md)); the guide is not written yet.
