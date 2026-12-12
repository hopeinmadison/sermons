# Fixing things

Everything about a sermon is a file in `data/`, so a correction is an edit to a file.
Make the change, push, and the site rebuilds within a few minutes.

A sermon's id is its date and title, such as `2021-02-14-church-membership`. It is the
file name in each `data/` folder and the last part of the sermon's address on the site.
Never change it: links to the page would break.

## Corrections live in `data/overrides.json`

Sermon details are rewritten from your feed or playlist whenever sermons are gathered, so
a correction made straight in `data/sermons/` would be lost. Put it in
`data/overrides.json` instead, keyed by sermon id. It is applied the next time sermons are
gathered: at the next scheduled run, when you run the workflow by hand, or when you run
`uv run python -m sermons.sync` yourself before pushing.

| To | Entry |
| --- | --- |
| Correct the speaker or passage | `{ "<id>": { "speaker": "John Smith", "passage": "Hebrews 10:24-25" } }` |
| Hide a sermon | `{ "<id>": { "hidden": true } }` |
| Note that a recording is incomplete | `{ "<id>": { "transcript_note": "Ended early due to recording failure" } }` |
| Correct where the sermon sits in a whole service | `{ "<id>": { "sermon": { "start": 1680, "end": 4370 } } }` |

A wrong speaker or passage is best fixed where it came from: the episode's description
([Where your sermons come from](sources.md)).

## A summary or transcript is wrong

Edit its file in `data/summaries/` or `data/transcripts/`. Or make it again, from
`tools/sermon-index`:

```sh
uv run python -m sermons.summarize --only <sermon-id>
uv run python -m sermons.transcribe --only <sermon-id>
```

If names keep being misheard, list your preachers and any unusual words in
`[transcription] hint` in `church.toml`.

## Topics

The list of topics is `data/topics.json`: each has a name, a one-line description and
synonyms, in groups. Each sermon is tagged from that list when it is summarized, and one
new topic may be added to the "Other" group when nothing fits. Edit the file to suit your
church before the first summaries if you can. To rename or merge topics later, edit the
file and the `topics` lists in `data/summaries/`.

## Check before you push

From `tools/sermon-index`:

```sh
uv run python -m sermons.check
```

It changes nothing. It reports an error for anything that would break the site, and
GitHub runs the same check before publishing. The files' format is in
[The data format](data-format.md).
