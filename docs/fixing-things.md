# Fixing things

Everything the kit knows about a sermon is in one small file, its record. A correction
is a change to that record: make it, check it, send it. The website is rebuilt with it a
few minutes later.

Run every command from the top of the repository. `SERMON` is a sermon's id, any part of
its id that no other sermon shares, or `latest`.

## See what a sermon has

```sh
uv run kit show SERMON
```

```
2026-03-08-the-good-shepherd: The Good Shepherd
  date         2026-03-08   [person, take-in]
  passage      John 10:1-18   [agent, read-transcript]
  places       youtube: https://www.youtube.com/watch?v=abc123XYZ_0   [agent, post-youtube]
  summary      In this sermon on John 10, John shows ...   [agent, read-transcript]
  title        The Good Shepherd   [person]
  ...
  plays from: youtube (youtube)
  on the website: yes
  every step of its flow is done
```

Each line is one piece of the sermon. The square brackets say what filled it: a person,
a program (`tool`) or an agent, and which tool.

## Correct a detail

```sh
uv run kit set SERMON title "The Good Shepherd"
uv run kit set SERMON speaker "John Smith"
uv run kit set SERMON passage "John 10:1-18"
uv run kit set SERMON date 2026-03-08
uv run kit set SERMON summary "In this sermon on John 10, John shows how ..."
uv run kit set SERMON topics '["The Person of Christ", "Assurance"]'
```

What you set is a person's word. From then on no tool and no agent replaces it: a step
that would have filled that piece says it was kept, and moves on.

The kit checks what you give and refuses what does not fit, in plain words
(`title: is empty.`). `uv run kit pieces` lists every piece and what it holds. A value
that is more than a word or a line (a list of topics, the sections, the bounds) is
written as JSON inside single quotes, as in the last line above.

Three things a correction does not do:

- **It does not change the sermon's id.** The id is the last part of the sermon's
  address on the website, so it stays as it was when the sermon went public, even when
  the title or the date is corrected. Links to the page keep working.
- **It does not change what is already posted.** A title corrected here is still the old
  title on YouTube, in the podcast and on Facebook. Correct it there too, by hand or by
  asking the agent that posts.
- **It does not publish itself.** See "Send the correction" below.

## Hand a piece back to the tools

To have a tool or an agent fill a piece again after a person set it, take it off first,
then do the step that gives it again:

```sh
uv run kit unset SERMON summary
uv run kit do SERMON read --again
```

`unset` removes the piece and the note of what filled it. For one place, name it:
`uv run kit unset SERMON places.youtube` takes off the link to that post (the post itself
is untouched), and `wording.youtube` takes off the words written for it. Taking off the
transcript or the picture deletes its file in `data/` too.

## Hide a sermon, or one place it is posted

```sh
uv run kit set SERMON hidden true        # off the website, and out of every flow
uv run kit set SERMON hidden false       # back again
uv run kit set SERMON places '{"youtube": {"hidden": true}}'    # stop playing from that place
```

A hidden sermon keeps its record and its files. Nothing is deleted, and nobody is asked
to work on it. Hiding a place tells the website not to play from it, which is what you
want when the post there has been taken down or made private.

## Add a note under the transcript

```sh
uv run kit set SERMON note "The recording ends early."
uv run kit set SERMON note ""            # take it away
```

## Do a step again

```sh
uv run kit do SERMON STEP --again
```

`STEP` is the step's name in the sermon's flow; `uv run kit next SERMON` and the flow's
page in `flows/` show them. A step that is a program runs at once. A step that is the
agent's is opened again: the job is written out afresh and the step waits for the new
answer ([Working with an AI agent](ai-agents.md)).

What to know before you do:

- **Only that step is done again.** What was made from its earlier result stays as it
  was. After transcribing again, do the reading step again too if you want the summary
  to follow the new transcript, then the subtitles, and so on down the flow.
- **A person's word is still kept.** A new reading does not replace a summary someone
  set by hand. Take the piece off first (above) if it should.
- **A posting step posts.** Doing `youtube` again puts the sermon up a second time
  unless the first post is taken down first. Correct a post where it is posted instead.
- **A step that works on the recording needs the recording on this machine,** in
  `work/<id>/`. When it is not there the kit says
  `needs recording, which this sermon does not have`. In a flow with a step that fetches
  the recording, do that step again first.
- **On a sermon still part-way through its flow,** a pause that was passed before the
  step was done again is asked again, since what the person said yes to has changed.

To run one tool on a sermon without touching its flow, with a setting changed for that
one run:

```sh
uv run kit use level-audio SERMON --target -14
```

## A wrong word in the transcript

Open `data/transcripts/<id>.json` and correct the text. Each line is one sentence:

```json
  [11.96, 18.22, "This morning we come to one of the best known pictures in all of Scripture."],
```

Change only the words between the quotation marks. Leave the two numbers, which are
where the sentence starts and ends in the recording, and leave the commas and brackets.

When the same names or words keep being misheard, give the transcriber a list of them in
`config/transcribe.toml`, and transcribe again:

```toml
hint = "John Smith, Habakkuk, propitiation, Providence Fellowship"
```

The church's name, and the sermon's title, speaker and passage when they are known, are
always given to it without being listed.

## The sermon starts or ends in the wrong place

For a recording of a whole service, `bounds` is where the sermon is in it, in seconds
from the start of the recording:

```sh
uv run kit set SERMON bounds '{"start": 1680, "end": 4370}'
```

Set it before the recording is cut, and the cut follows it. Once a recording has been
cut, the bounds are gone, because the recording is now the sermon and every time in the
transcript has moved with it.

To trim a cut recording further, set bounds again, measured on the cut recording, and do
the cutting step again. That cannot bring back what was cut away. Getting that back needs
the original recording put through the flow again, and we have not tried it.

## Topics

`data/topics.json` is the church's list of topics, in groups. Each has a name, a line
about it, and other words people search for ([the data format](data-format.md#the-topic-list)).
A sermon is tagged only with names from this list, and the website leaves out a name
that is not on it.

- **To suit the list to your church,** edit the file. Best done before the first
  sermons are read, since that is when they are tagged.
- **To rename or merge topics later,** change the list, then change the name in each
  sermon's `topics` and `sections` that used the old one. `uv run kit check` names every
  sermon that still has a topic the list lacks.
- **New topics.** When no topic fits, the reader may add one to a group called "Other".
  To stop that, set `new_topics = false` in `config/read-transcript.toml`.

## Check, then send the correction

```sh
uv run kit check
```

It changes nothing. It reads the settings, every sermon, every transcript, the flows and
the tools, and says what is wrong in plain words. An error is something that would break
the website; GitHub runs the same check before it publishes, and does not publish while
there is one.

Then send the change. In a flow that ends by pushing, do that step again:

```sh
uv run kit do SERMON publish --again
```

Or with git, by hand:

```sh
git add data
git commit -m "Correct the speaker of The Good Shepherd"
git push
```

## Editing a record by hand

`uv run kit set` and `uv run kit unset` are the safe way, because they keep the rules
and check the shape. A record is still a plain file, `data/sermons/<id>.json`, and can be
edited in any editor. If you do:

- Never change `id`, or the file's name.
- A piece a person changes by hand should lose its entry under `filled`, so the kit
  knows it is now a person's word ([the data format](data-format.md#what-filled-each-piece)).
- Run `uv run kit check` before sending it.
