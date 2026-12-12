# Getting started

This takes you from nothing to a live, searchable sermon website for your church. For the
picture of what you are setting up, read [How it fits together](how-it-works.md) first.

**The easy way is to let an AI agent do it.** Do step 1 yourself, open your copy in a
coding agent such as Claude Code, and ask it to set up Sermon Kit for your church by
following this guide. It will ask you for what it needs. See
[Working with an AI agent](ai-agents.md).

## Before you start: choose how to run it

[Ways to run it](setups.md) compares the setups we have tested. In short:

- **A back catalogue, or a YouTube playlist:** a coding agent on your own computer.
- **A podcast feed, week to week, nobody involved:** GitHub alone, with a free Gemini key.
- Both together is common: the agent for the first run, GitHub after.

## What you need

- **Your sermons online already**, as a podcast (Spotify for Creators, Buzzsprout,
  Subsplash and most others give you an RSS feed) or as a YouTube playlist. See
  [Where your sermons come from](sources.md); a podcast feed is the easier of the two.
- **A free GitHub account.** GitHub stores the project and hosts the site.
- **Something to write the summaries:** a free Gemini API key from
  [Google AI Studio](https://aistudio.google.com/apikey), or an AI agent you already use.
- **A computer for the first run**, if you have more than a handful of past sermons. Any
  computer works; one with an NVIDIA graphics card is far faster.

It costs nothing, as long as your repository is public. A custom address such as
`sermons.yourchurch.org` is free if the church already owns its domain.

## 1. Make your copy

On the [project's GitHub page](https://github.com/solafide-dev/sermon-kit), press **Fork**.

- **Owner:** your own account, or better, a free GitHub organisation made for your church,
  so the site belongs to the church and not to one person.
- **Name:** something like `sermons`.

A fork is public, which free hosting requires. It also keeps its link to this project, so
later improvements arrive with one button ([Updating](updating.md)).

GitHub switches workflows off in a new fork. Open the **Actions** tab of your copy and
press the button to enable them.

## 2. Describe your church in `church.toml`

Open `church.toml` in your copy. It is the only file you need to edit, and every setting
is explained beside it. The ones that matter first:

- `[church]`: name, town, website and time zone.
- `[weekly]`: who gathers new sermons each week. Leave it as `"actions"` unless an AI
  agent will do the weekly work ([Working with an AI agent](ai-agents.md)).
- `[site]`: the website's title and its public address (step 5).
- `[branding]`: the name in the header. Leave the look for later
  ([The website](website.md)).
- `[source]`: your podcast feed or YouTube playlist ([Where your sermons come from](sources.md)).
- `[bible.link]`: an optional link out to the translation your church reads from.

## 3. Add your Gemini key

Skip this if an AI agent will write the summaries.

In your repository on GitHub: **Settings → Secrets and variables → Actions → New
repository secret**. Name it `GEMINI_API_KEY` and paste the key. Never put the key in a
file that gets committed.

## 4. Turn on the website

**Settings → Pages → Build and deployment → Source: GitHub Actions.**

## 5. Choose the address

Without doing anything, the site is served at
`https://<owner>.github.io/<repository>/`. To use your own address instead:

1. With whoever manages the church's domain, add a `CNAME` record for `sermons` pointing
   at `<owner>.github.io`. (On Cloudflare, set it to "DNS only".)
2. In **Settings → Pages → Custom domain**, enter `sermons.yourchurch.org` and, once the
   certificate is ready, tick **Enforce HTTPS**.

Put the address you chose in `[site] url` in `church.toml`.

## 6. Bring in your sermons

- **A few sermons, from a podcast:** open the **Actions** tab, choose **Gather sermons and
  publish the site**, and press **Run workflow**. Each run handles up to three sermons.
- **A back catalogue, or a YouTube playlist:** follow [Your existing sermons](backfill.md)
  on your own computer, or ask your coding agent to, then push.

When the run finishes, the site is live.

## 7. Leave it running

From here new sermons arrive without your help (podcast), with one short job a week
(YouTube), or through an AI agent. See [Week to week without an agent](weekly.md) or
[Working with an AI agent](ai-agents.md).

## What has and has not been tested

This is young software. If something here is wrong, please open an issue.

- **Tested:** a podcast archive of about 370 sermons; YouTube playlists of 22 sermons and
  of 20 whole services; summaries of about 410 sermons written by a coding agent on a
  home computer; transcription on an NVIDIA card; publishing to GitHub Pages from a
  fork, in both `"actions"` and `"agent"` settings; a custom address.
- **Not yet tested:** a scheduled run that transcribes and summarizes since the project
  was rearranged into `tools/`; an agent with its own computer doing a whole week by itself; updating a fork
  with "Sync fork"; Cloudflare Pages as a host; the `paper` and `bold` themes beyond
  building; replacement page templates.
