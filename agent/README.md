# agent/

What the church's AI agent knows about doing this church's work, kept in the repository
so it is not lost. The agent writes everything here except this file.

There are two reasons it is kept here and not in the agent's memory or on its machine:

- **The church can change agents.** A new one reads this folder and carries on.
- **Someone can help.** When something goes wrong, the church, or the people who maintain
  Sermon Kit, can read what was done and why.

`AGENTS.md` at the top of the repository has the rules. This file has the layout and the
formats.

## What goes here

| Path | What it is | When it is written |
| --- | --- | --- |
| `agent/flow.md` | How this church's sermons are handled, step by step: where a recording comes from, what is done to it, where it is posted, and who approves what. | At set-up, and whenever the way of working changes. |
| `agent/decisions.md` | Each decision about how the work is done: the date, what was decided, why, and who decided. | When the decision is made. |
| `agent/hurdles.md` | Every snag the agent has hit doing this church's work, and what to do instead. | The day the snag is met. |
| `agent/tools/` | Tools the agent wrote for this church, each with a few lines at the top saying what it is for and how to run it. | When a tool is written or changed. |
| `agent/log/` | One file for each run of the work. | During the run, step by step. |

This is not the same folder as `.agent/` (with a dot), which holds prompt files while
summaries are written and is never committed.

## Nothing private, ever

The repository is public. Anyone can read this folder, and what is pushed stays in the
repository's history after the file is deleted. Never write here:

- a password, key, token or sign-in code;
- an email address or phone number;
- a link to, or the id of, a private file, folder or form;
- a home address, or anything else personal about someone.

Describe the thing in words: "the church mailbox", "the upload folder", "the form the
recording is sent through". Name a person by their role ("the pastor", "the person who
approves posts") unless the church has said names may be written.

`uv run python -m sermons.check` reads this folder and reports the obvious cases as
errors. Run it before every push. It cannot find everything, so read what you wrote.

If something private is pushed, tell a person at once. A password, key or code that was
pushed must be changed; deleting the file does not make it safe.

## `flow.md`

Written so that an agent which has never seen this church could do the work from it.
For each step, in order: what starts it, which tool or command does it, what it produces,
and where the agent stops for a person.

## `decisions.md`

Newest last. One entry each:

```markdown
## 2026-03-08: Post the sermon only, not the whole service

Decided by: the pastor.
Why: visitors look for the sermon, and the songs cannot be posted.
What changes: the recording is cut to the sermon before it is posted anywhere.
```

"Decided by" is a person's role, or "the agent". When the agent decides something itself,
it says so here; it does not leave the choice to be found in a log.

## `hurdles.md`

Things that got in the way, and the way round each. A new agent reads it before its
first run, so that nothing is discovered twice. Group it by the thing concerned (saving
to the repository, each site posted to, the recording's folder, email, the tools). For
each snag say what was tried, what happened, what works instead, and the date. Keep a
snag that has been solved, with its solution; mark it solved. When the way round is a
tool, name the tool in `agent/tools/`.

```markdown
## Saving to the repository

- 2026-03-08. The built-in GitHub connection asks a person to approve every save, and
  cannot be told to stop asking. Works instead: a token limited to this repository,
  kept in the agent's secure store, used by `agent/tools/push/`. Solved.
```

## `log/`

One file for each run, named for the date and what was done:
`2026-03-08-the-good-shepherd.md` for a sermon, `2026-03-08-back-catalogue-batch-3.md`
for other work. Write each step when it finishes, not at the end, so a run that stops
half-way leaves a record of what was already done. Before repeating a step, read the log:
a sermon must never be posted to the same place twice.

```markdown
# 2026-03-08 The Good Shepherd

- Agent: which agent and model did the run
- Flow: `agent/flow.md`
- Started: 2026-03-08 12:40 (church's time)
- Finished: 2026-03-08 13:25
- Result: finished (or: stopped at "Post to Facebook")

## Handed over

What arrived and how: the file's name, its length, the details given with it.

## Steps

| Step | Tool or command | Result | Time taken |
| --- | --- | --- | --- |
| Transcribe | `sermons.transcribe --only <id>` | 412 segments | 9 min |
| Summarize | `sermons.summarize` | written | 2 min |
| Post to YouTube | browser | posted | 6 min |

## Decisions

- Cut the recording at 1:43, after the opening prayer. Proposed by the agent, approved by
  the person who handed it over.

## Posted

| Place | Link |
| --- | --- |
| YouTube | https://youtu.be/... |

## Problems

Anything that failed, was retried, or looked wrong, with the message a command printed.

## Not done

Anything left for next time, or for a person.
```

Leave a heading in place with "None." under it when there is nothing to say, so a reader
knows it was not skipped.
