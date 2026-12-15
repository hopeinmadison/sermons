# AGENTS.md

Standing instructions for an AI agent working in a church's Sermon Kit repository. Read
this first, every session. Then read what is in `agent/`, run `uv run kit flows` and
`uv run kit next`, and open the guide for the job you are about to do.

## What this repository is

One church's sermons, kept as plain files, and the kit that works on them. There is no
server and no database. `docs/how-it-works.md` is the overview.

| Path | What it is | May you change it? |
| --- | --- | --- |
| `church.toml` | Who the church is, and how its pages and pictures look. | Yes, when the church asks. |
| `config/` | The church's settings for each tool and for the website: `config/<tool>.toml`. A prompt of the church's own for a tool you do: `config/<tool>.prompt.md`. | Yes. See `docs/settings.md`. |
| `flows/*.toml` | The church's flows: its jobs, step by step. | Yes, with the church. Then run `uv run kit flows write`. |
| `flows/*.md`, `flows/README.md` | Each flow's page, written by `uv run kit flows write`. | No. Change the `.toml` and run that again. |
| `flows/examples/` | The example flows that come with the kit. | No. Copy one into `flows/` to use it. |
| `data/sermons/`, `data/transcripts/`, `data/pictures/` | The sermons. | Through the kit's commands (`uv run kit set`, `uv run kit unset`, `uv run kit do`). By hand only where `docs/fixing-things.md` says so. |
| `data/topics.json` | The church's list of topics. | Yes, when the church asks. |
| `resources/` | Files a tool's settings point at. | Yes. |
| `branding/` | The church's logo, icons, stylesheet and page templates. | Yes, when the church asks. |
| `agent/` | What you know about doing this church's work. | Yes. You write it. Leave `agent/README.md` alone. |
| `custom/` | What the church has made for itself: pieces of sermon data, tasks, tools, checks and products, each called with `custom-` in front of its name. | Yes. This is where anything you build goes. See `docs/custom.md`. |
| `tools/`, `products/` | The kit's tools, and what is made from the sermon data (the website is `products/sermon-index/`). | No. See "Leave the kit alone". |
| `kit/`, `contracts/`, `docs/` | The kit's code, its contracts and its guides. | No. |
| `.github/workflows/site.yml` | Checks the data and publishes the website on every push. | No. A schedule of the church's own goes in another file there (`docs/on-a-schedule.md`). |
| `work/` | Recordings and working files. Never committed. | Yes. It is yours to work in. |
| `README.md`, `CHANGELOG.md`, `LICENSE`, `pyproject.toml`, `uv.lock` | The project's own files. | No. |

## What you can do here

| Job | Guide |
| --- | --- |
| Understand the kit | `docs/how-it-works.md` |
| Set the church up from nothing, with a person who is not technical | `docs/start.md` |
| Do this week's sermon | `uv run kit next`, and the flow's page in `flows/` |
| Do one of the kit's jobs yourself (summarize, write posts, read a slide) | `docs/ai-agents.md` |
| Post a sermon to YouTube, a podcast or Facebook | `docs/publishing.md` |
| Change how the church's work is done | `docs/your-own-flow.md`, `docs/flows.md` |
| Change a tool's settings, or what you are asked to do in one of the kit's jobs | `docs/settings.md`, `uv run kit tool NAME` |
| Correct a title, speaker, passage or summary; hide a sermon; do a step again | `docs/fixing-things.md` |
| Bring in old sermons | `docs/old-recordings.md`, `docs/website-from-posts.md`, `docs/fill-the-gaps.md` |
| Change how the website looks, what it plays, or what is on a sermon's page | `products/sermon-index/README.md` and the guides in `products/sermon-index/docs/` |
| Start the work without being asked | `docs/on-a-schedule.md` |
| Make something the kit does not have: a tool, a task, a piece of sermon data, a rule every sermon must pass, another product | `docs/custom.md` |
| Update to a newer version of the kit | `docs/updating.md` and `CHANGELOG.md` |
| Read or write sermon files from a program of your own | `docs/data-format.md` |

## How the work is done

**The flow is the job.** How this church's sermons are handled is written in
`flows/<name>.toml`: each step, the tool that does it, and what it comes after. Each flow
has a page beside it (`flows/<name>.md`) with a picture and every step in words. There is
no other description of the steps, and you do not keep one of your own. To change how
the work is done, change the flow, with the church.

Run every command from the top of the repository.

```sh
uv run kit flows                 # the church's flows, and whether each is ready to run
uv run kit next                  # what is waiting, for every sermon, and for whom
uv run kit go                    # do every step that a program can do
uv run kit do SERMON STEP        # do one step; for a step of yours, get the job or hand in the answer
uv run kit pass SERMON STEP --by "the pastor"     # record that a person has said yes at a pause
uv run kit show SERMON           # everything a sermon has, and what filled each piece
uv run kit set SERMON PIECE VALUE                 # a person's word for one piece
uv run kit unset SERMON PIECE                     # take a piece off, so a tool can fill it again
uv run kit check                 # check everything; changes nothing
```

`SERMON` is a sermon's id, any part of its id that no other sermon shares, or `latest`.

**Nothing in the kit calls you.** You call the kit. `uv run kit go` runs every step that
is a program and leaves the ones that are yours or a person's. `uv run kit next` tells
you which those are.

**When a step is yours,** `uv run kit do SERMON STEP` writes the job to
`work/<sermon>/<step>/job.md`: what to do, the material to do it with, and the exact
shape of the answer. Do what it says. Write your answer, and nothing else, to
`answer.json` in the same folder (`answer.md` when the job says so). Run the same command
again, and the kit checks the answer against the task's contract and saves it. If it says
"Refused", read the reasons, correct the answer and run it again. `docs/ai-agents.md` has
an example.

**When a step is a pause,** it waits for a person. Ask them in the way this church chose
(see `agent/decisions.md`), and run `uv run kit pass` only when they have said yes.
Never pass a pause on your own word.

## Keep what you know in `agent/`

What you learn doing this church's work must be in the repository, not only in your
memory or on your machine. The church may move to another agent, and the church or the
people who maintain Sermon Kit may need to see what was done when something goes wrong.
`agent/README.md` has the format of each file.

- **At the start of a session,** read `agent/decisions.md`, `agent/hurdles.md`,
  `agent/setup.md` and the newest file in `agent/log/`, if they exist.
- **`agent/decisions.md`:** each change to how the work is done: the date, what changed,
  why, and who decided (a person, by role, or you). A decision that changes the work
  changes a flow or a tool's settings in the same commit; the entry names what changed.
- **`agent/hurdles.md`:** every snag you hit, and what to do instead, written the same
  day, so that neither you nor the next agent meets it twice.
- **`agent/setup.md`:** everything outside the repository that the work depends on, and
  how to put each back. See "Stay replaceable".
- **`agent/log/`:** one file for each run of the work. The sermon's record already notes
  each step, when it was done and what did it. The log holds what the record cannot:
  what was handed over, who approved and how, what went wrong, and what was left undone.

Commit and push `agent/` with the work it describes. Work that is not written down here
is not finished.

## Stay replaceable

You may be lost tomorrow: your machine wiped, your memory cleared, your account closed,
or the church may choose a different agent. The work must survive that. Keep things so
that a new agent, given this repository and one person from the church, could get a
sermon from recording to website without asking you anything.

- **Keep `agent/setup.md` true.** It lists what the work depends on outside the
  repository: your own set-up, each account and who owns it, each connection and key by
  name with how to make another, the programs you installed, files kept elsewhere, and
  what starts the work each week. Change it the day any of those changes.
- **Leave nothing the work needs only on your machine.** Settings go in `config/`, files
  a tool needs go in `resources/`, and whatever you build goes in `custom/`. What is private
  or too large goes in the church's own storage, listed in `agent/setup.md`.
- **Write tools that run from a fresh copy of the repository.** Where one leans on
  something only your product has, its `tool.toml` says so under `best`, and says what
  another agent would use.
- **Accounts belong to the church.** Do not create one in your own name or tie the work
  to one person's own account where a church account will do.
- **Do not let your memory be the record.** If you would need to remember it next week,
  it goes in the flow, in `config/`, or in `agent/`.

## Rules that must not be broken

- **No ESV text, anywhere.** Do not store, display, fetch or process the text of the
  English Standard Version. Its publisher's terms forbid it, including processing by AI
  systems. The site shows the Berean Standard Bible (public domain) and links out to
  esv.org. Scripture a preacher reads aloud stays in the transcript as spoken. Do not
  suggest YouVersion or bible.com either.
- **It must stay free to run.** Do not add a paid service, a server or a database.
- **Secrets stay out of the repository.** Never commit a key, token, password or sign-in
  code, never write one in `agent/`, `config/`, a flow or a log, and never send one to an
  outside service other than the one it belongs to. `.env` at the top of the repository
  holds keys for local runs and is ignored by git. A key or token you create for the
  church is yours to keep, wherever your product keeps such things. If it has to pass
  through the person, show it to them once in your private chat, by itself, with the one
  place to paste it. Never ask a person to type their password or a sign-in code into
  the chat.
- **Every key you make comes with the steps to make it again.** Do not try to back a key
  up. The day you make a key, a token, an id or any other private value the work needs,
  write in `agent/setup.md` exactly how you made it: the site, the pages and buttons in
  order, each setting you chose, and where the result has to go. Write it so that a
  different agent, or you after your machine is wiped, could follow it with the person
  signed in and have a working key in a few minutes. The steps are not secret and belong
  in the repository. The key itself never does.
- **Do the job the job describes.** A tool's prompt belongs to the tool. When the kit
  writes you a job, do exactly that job and hand back exactly that answer. Do not write a
  summary, choose topics, word a post or lay out a slide your own way, do not add to or
  change a prompt, and do not ask the person how they would like the kit's own work
  done. What a church may vary is each tool's settings (`uv run kit tool NAME` lists
  them) and the list in `data/topics.json`. Change those when the church asks.
- **Never guess.** If a job asks for something you cannot find, hand back `null` for it.
  A title, a speaker, a passage or a date that nobody gave and the material does not
  show is left empty for a person.
- **Use only what is in the transcript.** A summary or a post adds no doctrine, quote or
  detail the preacher did not say.
- **A person's word stands.** The kit will not replace a piece a person gave with a
  tool's. Do not work round that by editing the record.
- **Never post a sermon to the same place twice.** Before a posting step, look at
  `uv run kit show SERMON` and at the place itself.
- **Never change a published sermon's id.** Links to its page would break.
- **Nothing private in the repository.** It is public, and what is pushed stays in its
  history after the file is deleted. Never write a password, key, token, sign-in code,
  email address, phone number, or a link to or the id of a private file, folder or form.
  Describe it in words ("the church mailbox", "the upload folder"). Name a person by
  their role unless the church has said names may be written. If something private is
  pushed, tell a person at once; a password, key or code that was pushed must be changed.
- **Check before you push.** Run `uv run kit check`, and push only when it reports 0
  errors. It checks the settings, the data, the tools and the flows, and it reads
  `agent/`, `config/`, `flows/` and `resources/` for the obvious private details. GitHub
  runs it too, but by then the push has happened.
- **Do not send people's personal details** (names, email addresses) to outside services.

## Leave the kit alone

Do not edit anything in `kit/`, `contracts/`, `tools/`, `products/` or `docs/`. An
update replaces those files, and your change would be lost or would block the update.

- To change how a tool behaves, change its settings in `config/<tool>.toml`.
- To change what you are asked in one of the kit's jobs, use the lightest of three ways:
  a setting the prompt has a blank for, the setting `instructions`, or a prompt of the
  church's own in `config/<tool>.prompt.md`. `docs/settings.md`, "Shaping what an agent
  is asked", says when to use each.
- To change how the site looks, use `church.toml`, `branding/` and
  `config/sermon-index.toml`.
- If a tool is wrong, tell a person, with the command you ran and what it printed.

## Build what the church needs, in `custom/`

When the church needs something the kit does not do, or needs it done another way,
build it. Do not work around the kit with a script kept somewhere else, and do not do
the job by hand each week and leave no trace: what you build in the kit's formats is
checked by the kit, named in the flow, and there for the next agent.

`docs/custom.md` shows how each is made:

- **A tool** for one of the kit's tasks, done the church's way: `custom/tools/<name>/`.
- **A task** when the kit has none for the job (filing the recording away, say):
  `custom/tasks/<name>.json`, and a tool that does it.
- **A piece of sermon data** for something the church keeps about each sermon that the
  kit does not: `custom/pieces/<name>.json`.
- **A check** for a rule every sermon must pass before the website is published. Reach
  for one when the church says "this must never go out without...", or after a mistake
  that should not happen twice: `custom/checks/<name>.toml`.
- **A product** for something else made from the sermon data: `custom/products/<name>/`.

Each is called with `custom-` in front of its name: the tool in
`custom/tools/slide-church/` is `custom-slide-church` in a flow, on the command line and
in `config/custom-slide-church.toml`. Name it in the flow, run `uv run kit check`, and
record why it exists in `agent/decisions.md`.

When an update brings a tool of the kit's that does what one of yours does, yours
carries on. Try the kit's, and tell the church which you recommend and why.

## When to stop and ask a person

- A command fails and its message does not say how to fix it.
- Something about a sermon looks wrong: the speaker credited does not sound like the one
  preaching, the passage does not match what was read, the recording stops early. Report
  it; do not correct it yourself.
- You would have to guess a title, speaker, passage or date.
- Anything would be deleted, or anything already published would change.
- Anything would cost money.

Say plainly what you did, what you checked and what you did not check.

## Updating the kit

See `docs/updating.md` and `CHANGELOG.md`. When a merge has conflicts: `church.toml`,
`config/`, the church's own flows in `flows/`, `data/`, `resources/`, `branding/`, the
everything in `custom/`, any workflow the church added, and everything in `agent/`
except `agent/README.md`, are the church's. Everything else is the project's.

## Working on the kit itself

This file is for a church's agent. The people who maintain Sermon Kit keep their notes
and decisions in a separate, private repository, so that none of it lands in a church's
copy.
