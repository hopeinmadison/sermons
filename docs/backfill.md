# Your existing sermons

A coding agent on your computer can do everything on this page for you: open your copy
of the repository in it and ask it to follow this guide
([Working with an AI agent](ai-agents.md)). The steps are the same either way.

Transcribing years of sermons is too much for GitHub's free machines, and for a YouTube
playlist it cannot happen there at all. So the first run happens on your own computer.
You do this once.

## Set up

1. Install [git](https://git-scm.com) and [uv](https://docs.astral.sh/uv/). uv installs
   the right Python and everything else.
2. Get your copy of the project and install the Sermon Indexer:

   ```sh
   git clone https://github.com/<owner>/<repository>.git
   cd <repository>/tools/sermon-index
   uv sync                # any computer
   uv sync --extra gpu    # instead, on a computer with an NVIDIA graphics card
   ```

Every command in these guides is run from that `tools/sermon-index` folder.

If you installed with `--extra gpu`, add `--extra gpu` after `uv run` in the commands
below (`uv run --extra gpu python -m ...`), or uv removes the graphics libraries again.

## 1. Gather

```sh
uv run python -m sermons.sync
```

This writes one small file per sermon into `data/sermons/`. To start with part of a large
back catalogue, add `--limit 20`.

## 2. Transcribe

```sh
uv run python -m sermons.transcribe --limit 1    # try one first
uv run python -m sermons.transcribe              # then the rest
```

Each sermon's audio is downloaded, transcribed and deleted. You can stop at any time and
run it again; it carries on where it left off.

How long it takes depends on the computer. With a mid-range NVIDIA card, a 25-minute
sermon takes well under a minute, and 22 sermons (8 hours of audio) took 11 minutes.
Without one, expect something nearer the length of the audio itself, so leave it running
overnight. The first run also downloads the Whisper model (about 1.6 GB).

Whisper mishears names it has not seen. List your preachers and any unusual words in
`[transcription] hint` in `church.toml` before a big run.

## 3. Summarize

Two ways. Both write a summary, topics and a tidied title for each sermon, using only
what is in the transcript. For a back catalogue we recommend the agent: it has worked
very well in our testing, and it is not held to a daily free quota.

**With a Gemini key (the default).** At the top of your repository, copy `.env.example`
to `.env` and put your key in it. `.env` is never committed.

```sh
uv run python -m sermons.summarize --limit 3     # try a few
uv run python -m sermons.summarize               # then the rest
```

The free tier allows a limited number of requests a day. When it runs out the command
stops; run it again the next day and it carries on.

**With an AI agent, and no key.** Set

```toml
[inference]
provider = "agent"
model = "the agent's name"   # only a label saved with each summary
```

Run `uv run python -m sermons.summarize`. It writes a prompt for each sermon to a file in
`.agent/` at the top of your repository and stops. Ask your agent to answer every
`.prompt.md` file there by writing a `.response.md` file beside it, holding the answer and
nothing else. Run the command again and the answers are read in. Delete `.agent/` when
done. Set the provider back to `gemini` afterwards if GitHub is to summarize new sermons.

## 4. Check, and look at it

```sh
uv run python -m sermons.check
uv run python -m sermons.build
uv run python -m http.server -d ../../dist 8000
```

The check should report 0 errors. Then open <http://localhost:8000>. See
[Fixing things](fixing-things.md) for corrections and [The website](website.md) to make
it yours.

## 5. Publish

From the top of your repository:

```sh
git add data church.toml
git commit -m "Add sermons, transcripts and summaries"
git push
```

GitHub rebuilds and publishes the site within a few minutes of every push.
