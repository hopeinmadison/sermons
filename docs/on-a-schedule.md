# Running it on a schedule

A flow says what is done to a sermon. It does not say when. **Nothing in the kit starts
by itself:** there is no timer in it, and the workflow that comes with it only publishes
the website when something is pushed. What starts the work is the church's choice, and
this page has the ways we know.

Whatever starts it, it runs the same commands:

```sh
uv run kit go --start     # look for new sermons, then do every step a program can do
uv run kit next           # what is left, and for whom
```

## What a timer can and cannot do

A timer can run programs. So a scheduled run does everything in a flow that is code:
importing, fetching, levelling, transcribing, slides, videos, subtitles, pushing. With
`answered_by = "gemini"` on the thinking tools ([Settings](settings.md)), it reads the
transcript and writes the posts as well.

It cannot do a step that is the agent's with no service behind it (posting, a designed
slide), and it cannot pass a pause. It does what it can, and leaves those waiting.

So:

| The flow | On a timer alone |
| --- | --- |
| [A website from what you already post](website-from-posts.md), with Gemini reading | Finishes by itself. Nobody does anything. |
| The same, with an agent reading | Gets as far as the transcript. The agent does the reading when it next looks. |
| Any flow that posts | Gets everything ready, and waits at the pause or the first posting step. |

## An agent's own schedule

An agent with its own computer usually has a way to wake itself: a schedule, a reminder,
or a message arriving. That is the natural way to run a flow that needs the agent
anyway.

Have it, each time it wakes:

1. Look for a new recording, wherever the church puts one, and take it in:
   `uv run kit start weekly --file ...`. For a flow that imports, there is nothing to
   look for; `go --start` does it.
2. Run `uv run kit go --start`.
3. Run `uv run kit next`, and do each step that is its own.
4. At a pause, ask the person in the way the church chose, and stop until they answer.

What we have found:

- Nothing outside can call an agent of this kind. One church's upload form emailed the
  agent's mailbox when a recording was sent, and the agent also checked on a schedule in
  case the email was missed.
- A run started by a schedule, with nobody there, behaves differently from one started in
  a chat: approval cards have nobody to press them, and sign-ins may have expired. Prove
  a scheduled run before relying on it ([Start here](start.md), stage 9).
- Write what starts the work, and where it is set, in `agent/setup.md`.

## A timer on your own computer

A computer that is on when the timer fires can run the whole of a flow's code, on your
own connection, which YouTube allows, and on your graphics card if it has one.

**Linux or macOS,** with cron (`crontab -e`). Sundays at three in the afternoon:

```
0 15 * * 0  cd /home/you/sermonkit && uv run kit go --start >> work/schedule.log 2>&1
```

**Windows,** with Task Scheduler:

```
schtasks /Create /TN "Sermon Kit" /SC WEEKLY /D SUN /ST 15:00 /TR "cmd /c cd /d C:\sermonkit && uv run kit go --start >> work\schedule.log 2>&1"
```

`work/` is never pushed, so the log stays on the machine. `git push` must work from that
account without asking for anything ([Posting to places](publishing.md), "Getting the
data to GitHub").

## GitHub's schedule

GitHub can run the kit on a timer for free, on its own machines, with no computer of the
church's switched on. It suits one case well: **a podcast feed, with Gemini doing the
reading.** It cannot fetch from YouTube, which refuses GitHub's machines, and it cannot
post.

**This example has not been run.** The earlier version of the kit ran on GitHub's
schedule for one church's live site. The workflow below is written for this version from
that one, and each command in it has been run on our own machines, but the file itself
has not yet run on GitHub. Run it by hand the first time (the **Run workflow** button)
and read its log.

The kit does not come with this file, on purpose: a schedule that ran in every church's
copy and did nothing in most of them would be noise. A church that wants it adds it.
Save it as `.github/workflows/sermons.yml` in the church's copy:

```yaml
name: Look for new sermons

on:
  schedule:
    - cron: "0 21 * * 0"        # Sundays at 21:00 UTC. GitHub's clock is UTC.
  workflow_dispatch:

permissions:
  contents: write               # to push the new sermon's data
  actions: write                # to start the website's workflow afterwards

concurrency:
  group: sermons
  cancel-in-progress: false

jobs:
  sermons:
    runs-on: ubuntu-latest
    timeout-minutes: 180
    steps:
      - uses: actions/checkout@v4

      - uses: astral-sh/setup-uv@v5
        with:
          enable-cache: true

      - name: Install ffmpeg
        run: sudo apt-get update && sudo apt-get install -y ffmpeg

      - name: Keep the speech-to-text model between runs
        uses: actions/cache@v4
        with:
          path: ~/.cache/huggingface
          key: whisper-large-v3-turbo

      - run: uv sync --locked --extra transcribe

      - name: Say who is saving
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"

      - name: Find new sermons, and do every step a program can
        env:
          GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}
        run: uv run kit go --start --limit 3

      - name: Publish the website
        env:
          GH_TOKEN: ${{ github.token }}
        run: gh workflow run site.yml
```

What it needs, and why each part is there:

- **The flow ends with `push-to-github`.** That step commits the new data and pushes it.
- **`GEMINI_API_KEY` as a repository secret** (Settings, Secrets and variables, Actions),
  and `answered_by = "gemini"` in `config/read-transcript.toml`.
- **The last step starts the website's workflow.** A push made by a workflow does not
  start other workflows, so the site would not rebuild by itself.
- **`--limit 3`** keeps one run short. GitHub's machines have no graphics card, and an
  hour of preaching takes them about an hour to transcribe. A back catalogue is better
  done on a computer of your own ([A website from what you already post](website-from-posts.md)).
- **The time** is in UTC, and GitHub may start a scheduled run late when it is busy.
- **If a step fails,** the run shows red in the Actions tab, nothing half-done is lost,
  and the next run picks up where this one stopped.

GitHub switches off a schedule in a repository that has had no activity for 60 days. A
weekly sermon is activity, so this only bites a church that stops for two months; press
**Enable workflow** in the Actions tab to start it again.

## Starting when a recording arrives

A timer is the simplest trigger, but a recording does not arrive on a timer. Where the
church hands recordings over through something that can send a message (a form, a
shared folder that notifies), have that message wake the agent, and keep the timer as
the fallback. The first step is then the same either way: take the recording in.

## Whichever you choose

- **Someone still has to look.** `uv run kit next` is the list of what is waiting for an
  agent or a person. A timer that nobody reads the result of will leave sermons at a
  pause for weeks.
- **A run is safe to repeat.** A step that is done is not done again, and an import adds
  only what is new.
- **Two runs at once are not safe.** Do not start a second while the first is working on
  the same folder.
