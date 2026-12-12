# Ways to run it

Use the kit however suits you. The tools and files are the same whoever runs them, so
you can start one way and change later. These are the setups we have run ourselves, with
what we found. A setup is listed as tested only if we have run it.

## At a glance

| | A coding agent on your computer | GitHub alone | An agent with its own computer |
| --- | --- | --- | --- |
| Who runs the tools | The agent, when you ask | GitHub, on a schedule | The agent, each week |
| Who writes summaries | The agent | Gemini, free tier | The agent |
| Needs an API key | No | Yes, a free one | No |
| Works with YouTube | Yes | No | Not known yet |
| Someone has to do something | Ask the agent | Nothing | Nothing, once set up |
| Notices when something looks wrong | Yes | No | Yes |
| Tested | Yes | Yes | In progress |

## A coding agent on your own computer

A coding agent (Claude Code, or any other that can run commands and edit files) opened in
your copy of the repository. It runs the tools on your computer and writes the summaries
itself.

- **What we found:** very good. Three churches' back catalogues, about 410 sermons, were
  summarized this way with Claude Code. It is what we recommend for a first run.
- **Why it suits a back catalogue:** it uses your computer's graphics card for
  transcription if there is one, and it is not held to a daily free quota.
- **YouTube works,** because your computer is on a home or office connection.
- **Cost:** whatever you already pay for the agent. No API key and nothing else.
- **Settings:** `[inference] provider = "agent"`. For weekly use too, `[weekly] run_by = "agent"`.
- **Guides:** [Your existing sermons](backfill.md), then [Working with an AI agent](ai-agents.md).

## GitHub alone, no agent

GitHub gathers, transcribes, summarizes and publishes on a schedule. Nobody's computer is
involved after the first run.

- **What we found:** a live site runs this way, week after week, from a podcast feed.
- **Needs a podcast feed.** YouTube refuses requests from GitHub's servers
  ([Where your sermons come from](sources.md)).
- **Limits:** up to three sermons a run, and Gemini's free daily quota. Neither matters
  for a weekly sermon; both matter for a back catalogue, which is why the first run is
  done another way.
- **Cost:** nothing.
- **Settings:** `[weekly] run_by = "actions"`, `[inference] provider = "gemini"`, and a
  free `GEMINI_API_KEY`.
- **Guide:** [Week to week without an agent](weekly.md).

## An agent with its own computer

An AI agent that has its own machine and can work without you starting it, such as Meta's
Muse or Grok's bot. It does the week's work and tells you what it added and what looked
wrong.

- **Where it stands:** being tested now. The commands are the same ones the setups above
  use, but we have not yet seen one of these agents do a whole week by itself.
- **Cost:** depends on the agent. Muse has a free account; Grok's bot is paid.

What we know so far comes from asking two of these agents to test their own machines in
December 2026. These are their results, not ours, and neither has yet run the kit itself:

| | Muse, free account | Grok's bot |
| --- | --- | --- |
| Transcribing a 5-minute clip with `large-v3-turbo`, no graphics card | 218 seconds | 51 seconds |
| So an hour-long sermon takes about | 45 minutes | 10 minutes |
| Fetching a short YouTube video's audio | Worked | Worked |
| Sending files to GitHub | Through its GitHub connector, with your approval each time | `git push`, with a token for the one repository |
| Works without you | No: it asks approval for most actions | Not shown yet |

A slow machine matters little for the website: a sermon has all week to be transcribed.
Whether YouTube lets these machines fetch a full sermon, week after week, is not known.
- **Settings:** `[weekly] run_by = "agent"`, `[inference] provider = "agent"`.
- **Guide:** [Working with an AI agent](ai-agents.md).

## Mixing them

The setups share the same files, so they combine. Two arrangements we have used:

- **A coding agent first, then GitHub.** The agent clears the back catalogue on your
  computer. Then set the provider back to `gemini` and let GitHub handle each new sermon.
- **A coding agent throughout.** For a YouTube playlist, where GitHub cannot fetch the
  video: after each sermon, open the agent and ask it to add this week's.

## By hand

Every step is a command a person can type, with a free Gemini key for summaries. See
[Your existing sermons](backfill.md) and [Week to week without an agent](weekly.md).

## Planned

Publishing one recording to YouTube, Spotify and Facebook from an agent, with
descriptions written from the sermon. Not built yet.
