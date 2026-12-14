# AGENTS.md

Instructions for an AI agent working in a church's Sermon Kit repository. Read this
first, every session. Then read what is in `agent/` (see "Keep what you know in
`agent/`"), and the guide for the job you are about to do.

## What this repository is

One church's sermons, kept as plain files, and the tools that work on them. There is no
server and no database. `docs/how-it-works.md` is the overview.

| Path | What it is | May you change it? |
| --- | --- | --- |
| `church.toml` | Every setting for this church. | Yes, when the church asks. |
| `data/` | The sermons: details, transcripts and summaries, one JSON file each. | Yes, in the format in `docs/data-format.md`. |
| `branding/` | The church's logo, icons, stylesheet and page templates. | Yes, when the church asks. |
| `agent/` | What you know about doing this church's work: how it is done, what was decided, tools you wrote, and a log of each run. | Yes. You write it. Leave `agent/README.md` alone. |
| `docs/` | The guides (none of them is an instruction file like this one), and `data-format.md`, the format every tool reads and writes. | No. |
| `tools/` | The tools. Each has its own `AGENTS.md`. | No. See "Leave the tools alone". |
| `.github/workflows/` | What GitHub runs. | Only the schedule times. |
| `README.md`, `CHANGELOG.md` | What the project is, and what changed in each version. | No. |

## What you can do here

| Job | Guide |
| --- | --- |
| Understand the kit and the ways to run it | `docs/how-it-works.md`, `docs/setups.md` |
| Set the church up from nothing, with a person who is not technical | `docs/start.md` |
| The same set-up, by hand | `docs/getting-started.md` |
| Bring in a back catalogue of sermons | `docs/backfill.md` |
| Add each week's sermon | `docs/ai-agents.md` |
| Post a recording to YouTube, Spotify and Facebook | `docs/publishing.md` |
| Correct a speaker, passage, summary or transcript; hide a sermon; edit topics | `docs/fixing-things.md` |
| Change how the website looks | `docs/website.md` |
| Update the tools to a newer version | `docs/updating.md` and `CHANGELOG.md` |
| Write sermon files from a tool of your own | `docs/data-format.md` |

## The tools

| Tool | What it does | Its instructions |
| --- | --- | --- |
| Sermon Indexer, `tools/sermon-index/` | Gathers sermons from a podcast feed or YouTube playlist, transcribes and summarizes them, checks the data, and builds the searchable website. | `tools/sermon-index/AGENTS.md` |

Run its commands from `tools/sermon-index`, as `uv run python -m sermons.<command>`.

## Keep what you know in `agent/`

How this church's work is done must be in the repository, not only in your memory or on
your machine. The church may move to another agent, and the church or the people who
maintain Sermon Kit may need to see what was done when something goes wrong.
`agent/README.md` has the layout and the format of each file.

- **At the start of a session,** read `agent/flow.md`, `agent/decisions.md`,
  `agent/hurdles.md`, `agent/setup.md` and the newest file in `agent/log/`, if they
  exist.
- **`agent/flow.md`:** how this church's sermons are handled, step by step, as it is
  done today. It is the only place a step is described. Write it when the church is set
  up.
- **`agent/decisions.md`:** each change to how the work is done: the date, what
  changed, why, and who decided (a person, by role, or you). It does not describe the
  work; `flow.md` does.
- **A decision that changes a step changes `flow.md` in the same commit.** Writing the
  decision down is not the change. Before you push, read `flow.md` from the top and
  make sure nothing in it, or in `agent/hurdles.md` or a tool's own notes, still
  describes the old way.
- **`agent/hurdles.md`:** every snag you hit, and what to do instead. When something
  blocks you and you find the way round it, write both down here the same day, so that
  neither you nor the next agent meets it twice.
- **`agent/setup.md`:** everything outside the repository that the work depends on, and
  how to put each back. See "Stay replaceable" below.
- **`agent/tools/`:** tools you write. Use the kit's tools in `tools/` wherever one does
  the job, so that the work is done the same way each time. Write your own only when
  none does, and say what it is for at the top of the file.
- **`agent/log/`:** one file for each run of the work, written step by step as you go:
  what was handed over, what each step did and how long it took, what was decided and by
  whom, what was posted where, and what went wrong. Read it before repeating a step.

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
- **Leave nothing the work needs only on your machine.** Put it in the repository; or,
  if it is private or too large, in the church's own storage, listed in
  `agent/setup.md`; or make it again with a script in `agent/tools/`.
- **Write tools that run from a fresh copy of the repository.** Where one leans on
  something only your product has, say so at the top of the file, and say what another
  agent would use.
- **Accounts belong to the church.** Do not create one in your own name or tie the work
  to one person's own account where a church account will do.
- **Do not let your memory be the record.** If you would need to remember it next week,
  it goes in `agent/`.

## Who does the weekly work

Read `[weekly] run_by` in `church.toml` before doing anything:

- `"actions"`: GitHub gathers, transcribes and summarizes new sermons on a schedule. Do not
  do that work yourself unless a person asks; you would be doing it twice.
- `"agent"`: you do it. Follow "What the agent does each week" in `docs/ai-agents.md`.

## Rules that must not be broken

- **No ESV text, anywhere.** Do not store, display, fetch or process the text of the
  English Standard Version. Its publisher's terms forbid it, including processing by AI
  systems. The site shows the Berean Standard Bible (public domain) and links out to
  esv.org. Scripture a preacher reads aloud stays in the transcript as spoken. Do not
  suggest YouVersion or bible.com either.
- **It must stay free to run.** Do not add a paid service, a server or a database.
- **Secrets stay out of the repository.** Never commit a key, token, password or sign-in
  code, never write one in `agent/` or a log, and never send one to an outside service
  other than the one it belongs to.
  `.env` at the top of the repository holds keys for local runs and is ignored by git.
  A key or token you create for the church is yours to keep, wherever your product
  keeps such things. If it has to pass through the person, show it to them once in your
  private chat, by itself, with the one place to paste it. Never ask a person to type
  their password or a sign-in code into the chat.
- **Every key you make comes with the steps to make it again.** Do not try to back a
  key up. The day you make a key, a token, an id or any other private value the work
  needs, write in `agent/setup.md` exactly how you made it: the site, the pages and
  buttons in order, each setting you chose, and where the result has to go. Write it so
  that a different agent, or you after your machine is wiped, could follow it with the
  person signed in and have a working key in a few minutes. The steps are not secret
  and belong in the repository. The key itself never does.
- **The tools decide how the website's content is made. You do not, and you do not ask.**
  A sermon page's transcript, summary, topics and timed sections are made by the kit's
  commands, with the kit's own prompts. When `summarize` writes a prompt for you, answer
  that prompt exactly as it is written, and nothing else. Do not write a summary, choose
  topics or cut sections your own way, do not change or add to a prompt, and do not ask
  the person how they would like these done or whether the kit's way "sounds right".
  That is true however freely you work elsewhere. The church's say over them is the
  settings in `church.toml` (`[summarize]`, `[features]`) and the list in
  `data/topics.json`; change those only when the church asks for a change. Your own
  judgement, and the church's taste, belong to work the kit has no tool for, such as the
  wording of a post or the look of a video.
- **Use only what is in the transcript.** A summary or description adds no doctrine, quote
  or detail the preacher did not say. Never reword a sermon's title.
- **Never change a published sermon's id.** Links to its page would break.
- **Nothing private in `agent/`, or anywhere else.** The repository is public, and what
  is pushed stays in its history after the file is deleted. Never write a password, key,
  token, sign-in code, email address, phone number, or a link to or the id of a private
  file, folder or form. Describe it in words ("the church mailbox", "the upload folder").
  Name a person by their role unless the church has said names may be written. If
  something private is pushed, tell a person at once; a password, key or code that was
  pushed must be changed.
- **Check before you push.** From `tools/sermon-index`, run
  `uv run python -m sermons.check`. Push only when it reports 0 errors. It checks the
  data, and it reads `agent/` for the obvious private details. GitHub runs it too, but
  by then the push has happened.
- **Do not send people's personal details** (names, email addresses) to outside services.

## Leave the tools alone

Do not edit anything in `tools/` or `docs/`. An update replaces those files, and your
change would be lost or would block the update. To change how the site looks, use
`church.toml` and `branding/`. If a tool is wrong, tell a person, with the command you ran
and what it printed. If the church needs something no tool does, write a tool of your own
in `agent/tools/`, and record why in `agent/decisions.md`.

## When to stop and ask a person

- A command fails and its message does not say how to fix it.
- Something about a sermon looks wrong: the speaker credited does not sound like the one
  preaching, the passage does not match what was read, the recording stops early. Report
  it; do not correct it yourself.
- You would have to guess a title, speaker, passage or date.
- Anything would be deleted, or anything already published would change.

Say plainly what you did, what you checked and what you did not check.

## Updating the tools

See `docs/updating.md` and `CHANGELOG.md`. When a merge has conflicts: `church.toml`,
`data/`, `branding/` and the schedule in `.github/workflows/site.yml` are the church's;
everything in `tools/` and `docs/`, and `AGENTS.md`, `README.md`, `CHANGELOG.md` and
`agent/README.md`, are the project's. Everything else in `agent/` is the church's.

## Working on the tools themselves

This file is for a church's agent. The people who maintain Sermon Kit keep their notes
and decisions in a separate, private repository (`solafide-dev/agents`), so that none of
it lands in a church's copy.
