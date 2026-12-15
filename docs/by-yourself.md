# Set up by yourself

The same set-up that [Start here](start.md) has an AI agent do, done by hand. It is for
someone comfortable with a terminal and with GitHub. If that is not you, use Start here:
you hand one message to an agent and answer its questions.

You do not need an agent to run the kit. You need one, or a free Gemini key, for the few
steps that take judgement: reading a transcript to summarize it, and writing the words
for a post.

## What you need

- **A free GitHub account.** GitHub stores the church's copy and hosts the website.
- **A computer** with [git](https://git-scm.com), [uv](https://docs.astral.sh/uv/) and,
  for anything that touches sound or video, [ffmpeg](https://ffmpeg.org). Any computer
  works. One with an NVIDIA graphics card transcribes far faster.
- **Your sermons,** wherever they are: a podcast, a YouTube playlist, or files on a disk.

It costs nothing, as long as the repository is public. A custom address such as
`sermons.yourchurch.org` is free if the church already owns its domain.

## 1. Make the church's copy

On the [project's GitHub page](https://github.com/solafide-dev/sermon-kit), press **Fork**.

- **Owner:** better than your own account is a free GitHub organisation made for the
  church, so the site belongs to the church and not to one person.
- **Name:** something like `sermonkit`.

A fork is public, which free hosting requires. It also keeps its link to this project,
so later improvements can be merged in ([Updating](updating.md)).

Then, in your copy:

1. **Actions** tab: press the button that enables workflows. GitHub switches them off in
   a new fork.
2. **Settings**, **Pages**, **Build and deployment**: set **Source** to **GitHub Actions**.

## 2. Get it onto your computer

```sh
git clone https://github.com/<owner>/sermonkit.git
cd sermonkit
uv sync
uv run kit check
```

`check` should report 0 errors. Every command in these guides is run from this folder.

## 3. Describe the church

Open `church.toml`. Every setting is explained beside it. The two that must be set are
the church's `name` and its `timezone`. The look of the site can wait
([The website](website.md)).

Then name the website in `config/sermon-index.toml`: its `title`, and its `url` (step 7
has how to choose the address).

## 4. Choose a way, and copy its flow

Pick the page that is nearest to what you want, and follow its "Set it up":

| You want | Read |
| --- | --- |
| A website from sermons you already post | [A website from what you already post](website-from-posts.md) |
| Everything done from one recording | [Automate the whole week](automate-the-week.md) |
| The sermon cut out of a live stream | [A sermon video out of the live stream](from-a-live-stream.md) |
| Video for a podcast | [A podcast that posts video too](podcast-to-video.md) |
| Old recordings online | [Years of old recordings, put online](old-recordings.md) |
| Missing transcripts or summaries filled in | [Fill the gaps](fill-the-gaps.md) |
| Something of your own | [Your own flow](your-own-flow.md) |

Each comes down to the same three things: copy an example flow into `flows/`, install
what its tools need, and give each tool the settings only the church can.

```sh
uv run kit flows          # "ready", or exactly what is still missing
uv run kit tools          # every tool, and whether it is set up on this machine
```

## 5. Decide who does the thinking steps

`read-transcript`, `write-posts` and `read-picture` need a language model. There are two
ways, and you can mix them ([Settings](settings.md), "Who answers a thinking step"):

- **A coding agent on your computer.** Open the folder in the agent you already use and
  ask it to "read `AGENTS.md`, then run `uv run kit next` and do the steps that are
  yours". Nothing needs a key. [Working with an AI agent](ai-agents.md) has more.
- **A free Gemini key.** Get one from
  [Google AI Studio](https://aistudio.google.com/apikey), put it in a file named `.env`
  at the top of the folder (`GEMINI_API_KEY=...`; the file is never pushed), and set the
  tools to use it:

  ```toml
  # config/read-transcript.toml
  answered_by = "gemini"
  ```

  `uv run kit go` then does those steps itself.

## 6. Do one sermon, and look at it

Follow your way's guide for the first sermon. Then build the site on your own computer
and look before anyone else does:

```sh
uv run kit build --no-pagefind
uv run python -m http.server -d dist 8000
```

Open http://localhost:8000. `--no-pagefind` skips the search index, which is quicker for
a look; leave it off to try search.

## 7. Publish it

```sh
uv run kit check
git add -A
git commit -m "Our first sermon"
git push
```

The push is what publishes. In the **Actions** tab of your copy, the run named **Check
the data and publish the website** checks everything and builds the site, and a few
minutes later it is live. If the check finds an error, nothing is published and the site
stays as it was; the run's log says what to fix.

Once a push from this machine works without asking you anything, tell the kit, so that a
flow's last step can do it for you:

```toml
# config/push-to-github.toml
[setup]
can_push = true
```

### The website's address

Without doing anything, the site is served at
`https://<owner>.github.io/<repository>/`. To use the church's own address instead:

1. With whoever manages the church's domain, add a `CNAME` record for `sermons` pointing
   at `<owner>.github.io`. (On Cloudflare, set it to "DNS only".)
2. In **Settings**, **Pages**, **Custom domain**, enter `sermons.yourchurch.org` and,
   once the certificate is ready, tick **Enforce HTTPS**.

Put the address you chose in `url` in `config/sermon-index.toml`.

## 8. Keep it going

Each time there is a new sermon, run your flow's command (its guide gives it; for most,
`uv run kit go --start`), do whatever `uv run kit next` says is waiting, and the last
step pushes.

To have it happen without you, read [Running it on a schedule](on-a-schedule.md).

## Posting without an agent

The tools that post to YouTube, a podcast host and Facebook are written as jobs for an
agent, because posting needs a signed-in account that the kit does not hold. Without an
agent, post the sermon yourself as you always have, then tell the kit where it is, and
the posting step is skipped:

```sh
uv run kit set latest places '{"youtube": {"id": "the-video-id", "url": "https://www.youtube.com/watch?v=the-video-id"}}'
```

The words written for each post are in `uv run kit show latest`, and the slide, the
video and the subtitles are in `data/pictures/` and `work/<sermon>/`.

## What has and has not been tested

- **Tested:** every command on this page, on Windows. Building the website from three
  churches' real data. A custom address, with the earlier version of the kit.
- **Tested:** the website workflow on GitHub. It has checked, built and published two
  churches' websites (22 and 247 sermons), each on a `github.io` address. If it fails
  for you, the run's log says where
  ([The website](website.md#how-it-gets-published) has what to do when the `publish`
  job fails), and please
  [open an issue](https://github.com/solafide-dev/sermon-kit/issues).
- **Not yet tested:** this version on macOS. On Linux, only checking and building the
  website have been run (on GitHub's machines); the earlier version ran in full on two
  agents' Linux machines.
