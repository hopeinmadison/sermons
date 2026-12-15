# Fill the gaps

> "My sermons are already here, but some are missing transcripts, summaries or pictures."

The sermons are already in the church's data. Some have everything; others lack a
transcript, a summary, topics or a picture. This flow gives each sermon only what it is
missing. A step whose result is already there is skipped, so nothing is done twice and
nothing that is there is replaced.

This is the example flow `fill-gaps`. Its page, with a picture, is
[flows/examples/fill-gaps.md](../flows/examples/fill-gaps.md).

## What happens, and who does it

| Step | What it does | Skipped when | Who |
| --- | --- | --- | --- |
| `fetch` | Downloads the recording from where the sermon is posted. | The sermon already has its transcript, so nothing needs the recording. | Code |
| `transcribe` | Turns the recording into a transcript. | The sermon has a transcript. | Code |
| `read` | Reads the transcript: a summary, topics, the passage. | The sermon has a summary. | The agent, or Gemini |
| `slide` | Draws the sermon's picture. | The sermon has a picture. | Code |
| `publish` | Sends the data to GitHub, which rebuilds the website. | | Code |

Unlike the other examples, this flow has no step that begins sermons. It works on
sermons that exist, and expects each to have a title, a date and somewhere it plays.

## What you need

- **Sermons already in `data/`:** brought in by another flow, written by another tool,
  or carried over from an earlier version of the kit.
- **A machine to transcribe on,** if transcripts are among what is missing.
- **Something to do the reading,** if summaries are: an agent, or a free Gemini key
  ([Settings](settings.md), "Who answers a thinking step").

## Set it up

```sh
cp flows/examples/fill-gaps.toml flows/fill-gaps.toml
uv sync --extra transcribe        # only if transcripts are missing
uv run kit flows write
uv run kit check
```

Add `--extra youtube` if the sermons play from YouTube. Those can only be fetched on a
home or office connection.

## Run it

**Put the sermons that need something on the flow:**

```sh
uv run kit join fill-gaps --missing transcript summary picture
```

That picks every sermon lacking any of the three. Name only the pieces you care about:
`--missing summary` leaves sermons without pictures alone. `uv run kit pieces` lists
every piece. To pick by hand instead, name the sermons:
`uv run kit join fill-gaps 2019-04-21-he-is-risen 2019-04-28-the-road-to-emmaus`.

**See what each needs:**

```sh
uv run kit next
```

**Do it:**

```sh
uv run kit go --limit 10       # ten sermons at a time, newest first
```

`go` does every step a program can do. The agent then does each `read` step that is
waiting, or `go` does those too when `read-transcript` is set to Gemini. A last `go`
pushes.

A sermon that was on another flow leaves it when it joins this one. For a sermon that
had finished its flow, nothing is lost: everything it has stays in its record.

## Doing a piece over

This flow never replaces what a sermon has. To make a summary again because the first
was poor, that is a different job:

```sh
uv run kit do SERMON read --again
```

[Fixing things](fixing-things.md) has the rest.

## Where it stands

The rules for skipping are covered by the kit's tests, and each tool in this flow has
been run on real sermons. **The flow has not yet been run across a real church's data
from start to finish.** Begin with `--limit 3`, and look at what it made before doing
the rest.

## Make it yours

- **Only transcripts and summaries:** delete the `slide` step and take it out of
  `publish`'s `after`.
- **Pictures with their own artwork:** name `slide-designed` in the `slide` step.
- **Subtitles or videos for old sermons:** add `make-subtitles` or `make-video` steps,
  and a posting step for wherever they go.
- **Anything else:** [Your own flow](your-own-flow.md).
