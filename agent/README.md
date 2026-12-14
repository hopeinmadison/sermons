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
| `agent/flow.md` | How this church's sermons are handled today, step by step: where a recording comes from, what is done to it, where it is posted, and who approves what. The only place a step is described. | At set-up, and in the same commit as any decision that changes a step. |
| `agent/decisions.md` | Each change to how the work is done: the date, what changed, why, and who decided. Not a description of the work. | When the decision is made. |
| `agent/hurdles.md` | Every snag the agent has hit doing this church's work, and what to do instead. | The day the snag is met. |
| `agent/setup.md` | Everything outside this repository that the work depends on, and how to put each back: the agent's own set-up, accounts, connections, keys (by name), programs, files kept elsewhere, and what starts the work each week. | At set-up, and whenever any of it changes. |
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

It says how the work is done today, and nothing else does. It has no history in it: no
"we used to", no "changed on". When a step changes, rewrite the step here, and put the
change and the reason in `decisions.md`. If `flow.md` and another file disagree,
`flow.md` is meant to be right, so fix whichever is wrong the day you notice.

## `decisions.md`

Newest last. One entry each:

```markdown
## 2026-03-08: Post the sermon only, not the whole service

Decided by: the pastor.
Why: visitors look for the sermon, and the songs cannot be posted.
What changes: the recording is cut to the sermon before it is posted anywhere.
Changed in flow.md: "Trim to the sermon" (new step), "Post" (posts the trimmed file).
```

The last line names the parts of `flow.md` that were rewritten for this decision, in
the same commit. An entry with nothing to put there changed nothing about the work, and
does not belong in this file.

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
  made by the steps in `agent/setup.md`, used by `agent/tools/push/`. Solved.
```

## `setup.md`

The other files say how the work is done. This one says what has to exist before it can
be done at all, so that the work can be started again from nothing: by a different
agent, or by the same one after it has lost its machine, its memory or its account.
The test is this: a new agent, given this repository and one person from the church,
gets a sermon from recording to website without asking the old agent anything.

Describe everything in words, as everywhere in this folder. Name a key; never write it.

```markdown
# What this work depends on

Last checked: 2026-03-08, by doing each step below.

## The agent

Which product and plan. Which of its features the work uses (its own email address, a
schedule, a place for keys, a browser) and how each was turned on.

## Accounts

| Account | Belongs to | Used for | If the sign-in is lost |
| --- | --- | --- | --- |
| GitHub organisation | the church mailbox | the repository and the website | reset by email to the church mailbox |

## Connections and keys

One entry for each key, token, id or other private value. The steps are the part that
matters: exact enough that another agent could follow them and have a working key in a
few minutes.

### Repository token

- What it can do: save files to this repository, and nothing else.
- Ends: never.
- Used by: `agent/tools/push/`.
- To make it again, with the person signed in to GitHub as the organisation's owner:
  1. Profile picture, Settings, Developer settings, Personal access tokens,
     Fine-grained tokens, Generate new token.
  2. Resource owner: the church's organisation. Repository access: only this
     repository. Permissions: Contents, read and write.
  3. Generate, and give the token to the agent's push tool the way the tool's own
     notes say.

## Programs on the agent's machine

Each program and model, the version that worked, and the command that installs it.

## Kept outside the repository

| What | Where | How to make it again |
| --- | --- | --- |
| Slide background and fonts | the church's storage, folder "Sermon assets" | `agent/tools/slide/fetch_assets.sh` |

## What starts the work each week

The schedule, reminder or message that begins a run, and where it is set.

## Starting again from nothing

The steps, in order, that take a new agent from this repository to a finished sermon.
```

Three things keep this true:

- **Nothing the work needs is only on the agent's machine.** A file the work uses is in
  the repository, or in the church's storage and listed above, or made again by a
  script in `agent/tools/`.
- **A tool runs from a fresh copy of the repository.** If it leans on something only
  one product has, the top of the file says what, and what another agent would use.
- **Accounts belong to the church, not to the agent or to one person.** Keys are not
  backed up anywhere. A key that is lost with the agent is made again from the steps
  above, which is why the steps have to be exact.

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
