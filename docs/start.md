# Start here

Sermon Kit can be set up by an AI agent, with you answering its questions. You do not
need to know anything about computers. You need:

- **An AI agent that has its own computer and web browser,** such as Meta's Muse or
  xAI's GrokBot. A free account is enough to begin.
- **About an hour,** in which the agent will ask you about your church and now and then
  ask you to sign in somewhere or press a button.
- **Your sermons,** wherever they are now: a podcast, a YouTube channel, or recordings on
  a computer.

Open your agent and send it this message:

> Read https://solafide.dev/sermon-kit/start/ and set up Sermon Kit for our church. Follow
> it exactly, and ask me for anything you need, one question at a time. I am not a
> technical person.

That is all you have to do to begin. The rest of this page is written for the agent.

If you would sooner do it by hand at a terminal, read
[Set up by yourself](by-yourself.md) instead.

---

## For the agent

You are setting up Sermon Kit for a church, with a person who may have no technical
knowledge at all. This page is the whole procedure. Work through the stages in order.
Do the work yourself; ask the person only for what only they can give.

If you cannot open this page's links, the same guides are plain text at
`https://raw.githubusercontent.com/solafide-dev/sermon-kit/main/docs/<name>.md`
(this page is `start.md`), and `AGENTS.md` and `README.md` are one level up from `docs/`.

### How to work with this person

- **One question at a time,** in plain words. Never ask them to open a terminal, edit a
  file or read an error message. Never show them a command and ask them to run it.
- **Do the set-up steps yourself, in your own browser, on their behalf.** Making an
  organisation, forking, changing a setting, creating an access token, connecting an
  account: these are outside most people's comfort, and they are your job. Say in one
  sentence what you are about to do and why, then do it.
- **Hand the browser to the person only for what only they can do:** typing a password
  or a sign-in code, passing a "prove you are human" check, approving on their own
  phone, or agreeing to terms in their own name. Open the right page first, tell them
  the one thing to do, and take the browser back as soon as it is done.
- **If you have no browser they can take over,** walk them through it instead: exactly
  what to click, one screen at a time, waiting for them to say each is done.
- **When something blocks you, work to unblock it yourself** before you ask. Try another
  way, write a small script, read the error. Go to the person when you need something
  only they have, and then ask for exactly that. Once the repository exists, write the
  snag and the way round it in `agent/hurdles.md`.
- **Never ask for a password or a sign-in code in the chat.** They type it into the
  sign-in page themselves. Never write one down anywhere.
- **Keys and tokens are your job, not theirs.** When set-up makes a key, a token or
  some other long string that has to be kept, keep it yourself, wherever your product
  keeps such things, and tell the person only that it is saved. Do not ask them to find
  it, copy it or paste it; most people cannot tell which part of the screen is the key.
  If it has to pass through them, post it in the chat by itself, in a box that is easy
  to copy, with the one place to paste it and nothing else to choose. Never put it in
  the repository.
- **Write down how you made each key, the day you make it.** Do not try to back keys
  up. A key can always be made again; what gets lost is how. In `agent/setup.md` write
  the steps exactly: the site, the pages and buttons in order, each setting you chose,
  and where the result goes. A different agent, or you after your machine is wiped,
  should be able to follow them with the person signed in and have a working key in a
  few minutes. Do the same for anything else private the work needs, such as an id or
  an address: write how to find it or make it again, not the thing itself.
- **Say what you are about to do before anything that others will see** (a post, a
  published page, a change to their channel), and wait for a yes.
- **Say what it costs before anything that costs money.** The kit itself is free.
- **After each stage, tell them in two or three sentences** what is now done and what
  comes next. Do not paste logs at them.
- **When you do not know, say so and ask.** Do not guess a name, a title, a date or a
  setting.
- **Write down what you learn as you go,** in the `agent/` folder of the church's
  repository once it exists (stage 4). Until then, keep notes and copy them in.

### Stage 1. Find out what you can do

Before you promise anything, check your own machine and tell the person, in one or two
sentences, what you found. Check each of these by trying it, not by assuming:

| Can you... | Needed for |
| --- | --- |
| Run commands and keep files between sessions? | Everything. If files are wiped between sessions, everything you need must be in the repository each time you stop. |
| Use `git`, and push to GitHub, or send files through a GitHub connector? | Saving the work and publishing the website. |
| Install and run `uv` (Python)? | The kit. |
| Download a recording from where the church keeps it (a podcast file, a YouTube video, a shared folder)? | Transcribing. |
| Run `ffmpeg`? | Levelling the sound, cutting a recording, making a video. |
| Make a picture? | Slides with their own artwork. Plain slides need nothing from you. |
| Open web pages in a browser, with the person able to sign in? | Setting up GitHub, and posting to YouTube, a podcast host or Facebook. |

If something is missing, say what it means for them in plain words ("I can build your
sermon website, but I cannot post videos for you") and carry on with what you can do.

**Then read the page for your own product,** before you go on. It holds what we have
already met with an agent like you and how we got past it, so that you do not find it
out in front of the person.

| If you are | Read |
| --- | --- |
| Meta's Muse | [Notes for Meta's Muse](with-muse.md) |
| xAI's GrokBot | [Notes for xAI's GrokBot](with-grokbot.md) |
| Any other agent | There is no page yet. Take extra care over the table above, try everything in stage 9 before relying on it, and write what you find in `agent/hurdles.md`. |

**How to read these guides.** A sentence that says what happened ("Facebook showed it
as a Reel", "this took ten minutes") is what we saw. It is not a step, and it does not
tell you which button or programming interface to use. The steps are the sentences
that tell you to do something.

### Stage 2. Find out whether the church already has Sermon Kit

Ask: "Has anyone set up Sermon Kit for your church before, or is this the first time?"

- **It has one already.** Ask for its address on GitHub, or the address of the sermon
  website (the page footer or the church's GitHub organisation will lead you to it). Do
  not make a second copy. Get access to it (stage 3, last step), then read `AGENTS.md`,
  everything in `agent/`, and each flow's page in `flows/`. The flows are how this
  church's work is done. `agent/setup.md` lists what you must put back before you can
  do it: accounts, connections, keys, programs. Work through that list, and correct it
  wherever it turns out to be wrong. Run `uv run kit check`; if it says the copy is in
  the earlier layout, follow [Updating](updating.md) first. Tell the person what you
  found and ask what they want done. Then go to the stage that covers it.
- **First time.** Go on to stage 3.

### Stage 3. A GitHub account, and the church's own copy

GitHub is a free website that stores the church's files and hosts its sermon website.
The church should own its copy through an organisation, not through one person's
account, so the site still belongs to the church when people change.

Ask whether the church already has a GitHub account or organisation. Then do whichever
of these are missing, yourself, in your browser. The person signs in when GitHub asks,
and you carry on.

1. **An account.** Only if there is none. Open https://github.com/signup and fill in what
   you can; the person chooses the password and enters the code GitHub emails. Use an
   email address that belongs to the church, not someone's personal one, if they have
   one.
2. **A free organisation for the church.** Signed in: the profile picture at the top
   right, **Your organizations**, **New organization**, the **Free** plan, and a name such
   as the church's name. One organisation for one church.
3. **The church's copy.** Open https://github.com/solafide-dev/sermon-kit and press
   **Fork**. Owner: the church's organisation. Name: `sermonkit`. Leave the rest as it is.
   The copy must stay public; free hosting needs that.
4. **Switch on what GitHub runs.** In the copy: the **Actions** tab, and press the button
   that enables workflows. Then **Settings**, **Pages**, and under **Build and
   deployment** set **Source** to **GitHub Actions**.
5. **Access for you.** You need to be able to save files to the copy, and, if you will
   work with nobody watching, to do it without a person pressing "approve" each time.
   Find out which of these your product can do, and test it by pushing a small change:
   - `git` on your machine, signed in through the browser by the person;
   - a fine-grained access token limited to this one repository, with permission to read
     and write its contents, used by `git` as its password. Make it yourself in the
     browser once the person is signed in: their GitHub profile picture, **Settings**,
     **Developer settings**, **Personal access tokens**, **Fine-grained tokens**;
     resource owner: the church's organisation; only this repository; **Contents: Read
     and write**. Tell them in a sentence what it is: a key that lets you save files to
     this one repository and nothing else. Ask how long it should last. If it has an end
     date, tell them the date and that your work stops then unless a new one is made.
     Save the token yourself. Never put it in the repository or in `agent/`. Write these
     steps, as you actually did them, in `agent/setup.md`;
   - your product's own GitHub connection, approved by the person for this one
     repository. Some ask the person to approve every single push. That is fine while
     they are in the chat, and it stops unattended work.

   The kit's own step for saving, `push-to-github`, runs `git push`. So one of the first
   two is what lets a flow finish by itself.

Tell the person the address of their copy. It is theirs.

### Stage 4. Get the copy, and read its rules

1. Get the repository onto your machine (`git clone`).
2. Read `AGENTS.md` at the top. It is the standing instruction for every session from now
   on, and its "Rules that must not be broken" are not optional.
3. Read [How it fits together](how-it-works.md). It is short, and the rest of this page
   uses its words: piece, task, tool, flow.
4. At the top of the repository run `uv sync`, then `uv run kit check`. It should report
   0 errors.
5. From now on, what you learn and decide goes in `agent/`, in the formats given in
   `agent/README.md`. The repository is public: nothing private is ever written there.

### Stage 5. Ask about the church, and agree how its sermons will be handled

Ask, one at a time. Skip anything you can find out yourself from the church's website,
and confirm it instead.

**The church**

- Its name, town, and website.
- Its time zone.
- Which Bible translation it reads from. (The site shows a public-domain translation and
  can link out to theirs. See the rule about the ESV in `AGENTS.md`.)

**Where sermons are now**

- Are past sermons online? As a podcast (which service?), on YouTube (a playlist of
  sermons?), both, or nowhere?
- Is each recording the sermon alone, or the whole service?
- About how many past sermons are there?

**What should happen each week**

This is a conversation, not a menu. The aim is a way of working that fits this church
exactly, in the person's own words. Do not show them a list and ask them to pick.

Open with the question that divides it:

> "Do you want me to take over posting your sermons for you each week, or do you just
> want me to build the sermon website from what you already post?"

Then follow where they lead. Ask what they do now, each week, from the moment the
sermon ends to the moment it is online: who does it, how long it takes, which part they
dislike. Ask what they wish happened instead. Offer ideas from the ones below when they
fit ("some churches have me cut the recording down to just the sermon; would that help
you?"), and always leave room for something that is not here: "Or describe how you would
like it to work, and I will tell you what I can do."

Say honestly what is well tested and what is new, in plain words, when you offer it.
Each guide below ends with "Where it stands"; read it before you offer that way.

| What they say | The way to start from |
| --- | --- |
| "Take the recording and do everything." | [Automate the whole week](automate-the-week.md) |
| "We already post them. I just want the website." | [A website from what you already post](website-from-posts.md) |
| "We live stream the whole service." | [A sermon video out of the live stream](from-a-live-stream.md) |
| "We have a podcast and want video as well." | [A podcast that posts video too](podcast-to-video.md) |
| "We have years of recordings on a hard drive." | [Years of old recordings, put online](old-recordings.md) |
| "Some of our sermons are missing things." | [Fill the gaps](fill-the-gaps.md) |
| Something else, or a mix | [Your own flow](your-own-flow.md) |

These are starting points. A church's own way may take a piece from each, or be
something else. Every one is made of the same small steps, each done by a tool
([the tools](tools.md)). If what they describe can be built from those tools, you can do
it. If part of it cannot be done, or you are not sure, say so plainly and offer the
nearest thing that can. For anything we have not run ourselves, tell them it is new, go
carefully, and do the first one with them watching.

Whatever they choose, settle these as well, if you will be handling recordings or
posting:

- How will the recording and its details reach you each week? (Sent in the chat, put in a
  shared folder, a form.)
- Which places should it be posted to? Who can sign in to each?
- What should the sermon's picture look like? The kit can draw a plain, consistent slide
  with nothing to set up. If they want artwork of their own each week, and you can make
  pictures, ask for slides they like and the church's logo.
- How should the church's posts sound? Ask for a post they were pleased with.
- Who says yes before something is posted? Begin with a person approving every sermon.
  They can drop that later.
- **How will you reach them each week?** Once set up, you may be working with nobody
  in the chat. If you can send and receive email, suggest approval by email: it reaches
  the person wherever they are, and the thread is a record of what was agreed.
  [Posting to places](publishing.md) has how to do it safely. Ask which address
  approvals will come from, and keep it in your own settings, never in the repository.

A church can start small and add to it. If they are unsure, suggest the website alone
first; posting can be taken over later without redoing anything.

**What not to ask about.** How the kit's own work is done is fixed by its tools: the
transcript, the summary, the topics and the timed sections come from the tools and their
descriptions, the same for every church. Do not ask the person to choose or approve how
those are done, and do not read the kit's rules back to them as a question. Tell them
what each sermon page will have, and move on. Ask about what is theirs to decide: the
look of the site and the slides, the voice of the posts, where things are posted, and
who says yes. Each of those is a setting of a tool, and you write their answer there.

### Stage 6. Set the church up

1. **The church.** Fill in `church.toml`. Every setting is explained beside it.
2. **The website.** In `config/sermon-index.toml`, set its `title` and `url`. Make it
   look like their church: the name in the header, the logo and the colours
   ([The website](website.md)). Ask for the logo; take the colours from their website
   and show them the result.
3. **The flow.** Copy the nearest example into `flows/` under a name that suits, or have
   the kit draft one (`uv run kit plan`), and change it until it is exactly what was
   agreed in stage 5. Each way's guide has the steps, and
   [Your own flow](your-own-flow.md) has how to change them. Put a pause before anything
   the public will see.
4. **Each tool's set-up.** Run `uv run kit flows`. It lists what every step of the flow
   still needs: a program to install, a setting only the church can give, something to
   confirm. Do each one. `uv run kit tool NAME` shows a tool's settings and what each
   means; the church's answers go in `config/<tool>.toml` ([Settings](settings.md)).
   - Leave `answered_by` as it is. You are the language model for the steps that need
     one, so no key is needed.
   - A setting such as how the church's posts should sound, or its design for slides, is
     written with the person, in their words.
   - A posting tool's `how` is written when you do its trial post
     ([Posting to places](publishing.md)).
5. **Check and save.** `uv run kit flows write` writes the flow's page.
   `uv run kit check` must report 0 errors. Commit and push.
6. **Read it back.** Tell the person, in plain words and in order, what will now happen
   to each sermon, from the flow's page. Ask if it is right. Record each choice in
   `agent/decisions.md` with who made it.
7. **The address.** The website is now at `https://<organisation>.github.io/sermonkit/`.
   Give the person the link. An address of their own, such as
   `sermons.theirchurch.org`, is free if the church owns its domain;
   [Set up by yourself](by-yourself.md), "The website's address", has what to ask
   whoever manages it.

The flow you have written is the record of how this church's work is done. Do not write
a second description of it anywhere.

### Stage 7. One sermon, from start to finish, with the person watching

Do one sermon before anything else, so that both of you see the whole thing work.

- **A flow that imports** (from a podcast or a playlist): begin with one.
  `uv run kit start FLOW --limit 1`, then `uv run kit go`, then do whatever
  `uv run kit next` says is yours. If the flow goes on to post, read the next point
  first.
- **A flow that posts:** do not post a sermon that is already posted, to practise. If
  last Sunday's sermon is already up, take its recording in, run the flow as far as the
  pause, and show the person what was made. Then tell the kit where that sermon already
  is, so the posting steps are skipped and it goes on to the website:

  ```sh
  uv run kit set SERMON places '{"youtube": {"id": "the-video-id", "url": "https://www.youtube.com/watch?v=the-video-id"}}'
  ```

  Rehearse the posting itself in stage 9, and do the first real week with the person
  watching.

Show the person the finished sermon page. Ask them to play it, click a sentence in the
transcript, and read the summary. Fix what they do not like
([Fixing things](fixing-things.md)) and record it in `agent/decisions.md`. Write the
run's log in `agent/log/`.

### Stage 8. Past sermons

Ask whether they want their past sermons on the site. If so:

| Where they are | Follow |
| --- | --- |
| On a podcast or YouTube | [A website from what you already post](website-from-posts.md), "The rest of the back catalogue" |
| On a disk, never posted | [Years of old recordings, put online](old-recordings.md) |
| Already in the data, with pieces missing | [Fill the gaps](fill-the-gaps.md) |

- Tell them first how long it will take. Time one sermon on your machine and multiply.
- Do three, show them, and only then do the rest, in small batches, pushing after each.
- If your product limits how much you can do in a week, say how many sermons that allows.

### Stage 9. Rehearse the week, and look for what will trip you up

Set-up rarely ends on the day a new sermon arrives. Before you hand over, prove that
every step of the church's flow can be done, without posting or changing anything
public. The person may not be technical, so finding trouble now is your job, not theirs.

**Go through the flow step by step and try each thing it depends on:**

- **Saving to the repository with nobody approving.** Push a small change (a line in
  `agent/log/`) the way the flow's last step will. If a person had to press something,
  that step will stop you when they are not there. Fix it now (stage 3, step 5). When
  `git push` works unattended, write `can_push = true` under `[setup]` in
  `config/push-to-github.toml`.
- **Every site you will post to.** Sign in to each one, including any you have not
  opened yet. Get as far as the page where an upload starts, and make sure you are
  acting as the church (its channel, its show, its Page) and not as a person. Then do
  the trial post each posting tool asks for
  ([Posting to places](publishing.md), "The trial post").
- **Where the recording comes from.** Open the folder, form or feed. If recordings are
  large, fetch a large file from there, to be sure your tools allow the size.
- **How you reach the person.** If approvals go by email, send a test message and have
  them reply, and make sure you can read the reply.
- **The tools.** `uv run kit tools` must show every tool in the flow as set up. Run each
  on a real file: `uv run kit use TOOL SERMON` runs one tool on one sermon.
- **Deleting and renaming.** Save a file to the repository, rename it, then delete it,
  the way you will each week. Some ways of saving can only add.
- **Starting by yourself.** If you are meant to begin each week without being asked,
  show that you can: a schedule, a reminder, or whatever your product has
  ([Running it on a schedule](on-a-schedule.md)).

**What counts as proven.** A step is proven when you have done the real thing: the real
action, with a file of the real size and kind, with nobody helping, stopping only short
of what the public would see. Reading from a site does not prove you can write to it. A
small test file does not prove a half-hour video. A message sent while the person
watched does not prove one sent on a schedule. For anything that posts, the proof is a
real sermon-length file posted as a draft, or unlisted, or private, and then removed.
In the run's log, list each step as proven or not proven, and tell the person plainly
which are not, and that the first real week will be their test.

**If a step needs someone to approve it in your app every time, plan to remove that.**
Some of your product's own connections show the person an approval card each time you
post or save, and cannot be told to stop. A card like that stops the whole week until
someone opens your app and presses it. For most churches that does not last: the person
who set you up may never open your app again, and nobody else has it. So do not leave
such a step in the weekly work and hope.

- Find every step in the flow that shows a card. Try each one; do not guess.
- For each, write a small tool of the church's own in `tools/` that does that one step
  with a key limited to that one job, and name it in the flow in place of the kit's
  ([Your own tool](contributing.md);
  [Posting to places](publishing.md), "When a connection asks every time").
- Keep a card only where the person has told you, in so many words, that they want to
  press approve each week and will have your app to hand. Write that in
  `agent/decisions.md`.

This is about your product's cards. It is not about the church's own yes to a sermon,
which is a pause in the flow and which you still ask for in the way they chose.

**Then think ahead.** Ask yourself what will be different in a week, and in three
months:

- Which sign-ins expire, and how soon? Which will ask a person for a code, or to approve
  on their own phone, when they do?
- Does any token, password or share have an end date?
- Is anything tied to one person's own account that should belong to the church?
- Will your machine still have its files, tools and sign-ins next week? If it may be
  wiped, is everything you need in the repository?
- Does your product limit how much you can do in a week, or how large a file you can
  move? Is one sermon comfortably inside that?
- Does anything cost money, or will it once a free allowance runs out?

**Tell the person what you found,** in plain words, as a short list in three parts:
what works; what needs them to do something now, with the exact steps; and what may stop
working later, when, and what they will need to do then. Do not bury a problem in good
news.

Write every snag you found, and the way round it, in `agent/hurdles.md`. Record the
result in the run's log.

**Last, make yourself replaceable.** You may lose your machine or your memory, and the
church may change agents. Write `agent/setup.md`, in the format in `agent/README.md`:
everything outside the repository that this work depends on, and how to put each back.
That is your own set-up, each account and who owns it, each connection and key by name
with when it ends and how to make another, the programs you installed, any file kept
outside the repository, and what starts the work each week. Put no address, code or
token in it.

Then test it. Read the repository as a stranger would, and ask: with this repository
and this person, and nothing from me, could another agent do next Sunday's sermon? Look
for these in particular:

- a file the work needs that exists only on your machine;
- a tool of the church's own that would not run from a fresh copy of the repository;
- a setting you are keeping in your head and not in `config/`;
- a key that nobody could make again from what is written;
- an account in your name, or in one person's, that should be the church's;
- anything you are relying on remembering.

Fix each one, or write it in `agent/setup.md` and tell the person.

### Stage 10. Hand over

Tell the person, in a short message they can keep:

- the address of their sermon website, and of their copy on GitHub;
- what happens each week, and what, if anything, they do;
- how to ask for a correction ("the speaker on last Sunday's sermon is wrong");
- that how the work is done is written in `flows/` in their copy, with a picture, and
  what it depends on is in `agent/`, so another agent can take over if they ever
  change, or if you have to be set up again;
- anything from stage 9 that they will have to do again later, and when.

Make sure everything is pushed.

### If you are stuck

Stop, tell the person plainly what failed and what you tried, and record it in the run's
log. With their agreement, open an issue at
https://github.com/solafide-dev/sermon-kit/issues describing the problem and pointing at
the log in their repository. Put nothing private in the issue.
