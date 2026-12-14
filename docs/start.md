# Start here

Sermon Kit is set up by an AI agent, with you answering its questions. You do not need to
know anything about computers. You need:

- **An AI agent that has its own computer and web browser,** such as Meta's Muse or
  Grok's bot. A free account is enough to begin.
- **About an hour,** in which the agent will ask you about your church and now and then
  ask you to sign in somewhere or press a button.
- **Your sermons,** wherever they are now: a podcast, a YouTube channel, or recordings on
  a computer.

Open your agent and send it this message:

> Read https://solafide.dev/sermon-kit/start/ and set up Sermon Kit for our church. Follow
> it exactly, and ask me for anything you need, one question at a time. I am not a
> technical person.

That is all you have to do to begin. The rest of this page is written for the agent.

---

## For the agent

You are setting up Sermon Kit for a church, with a person who may have no technical
knowledge at all. This page is the whole procedure. Work through the stages in order.
Do the work yourself; ask the person only for what only they can give.

If you cannot open this page's links, the same guides are plain text at
`https://raw.githubusercontent.com/solafide-dev/sermon-kit/main/docs/<name>.md`
(this page is `start.md`), and `AGENTS.md` is one level up from `docs/`.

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
  some other long string that has to be kept, store it yourself in your product's secure
  store, and tell the person only that it is saved. Do not ask them to find it, copy it
  or paste it; most people cannot tell which part of the screen is the key. If you
  cannot read it off the page or cannot save it yourself, and it has to pass through
  them, post it in the chat by itself, in a box that is easy to copy, with the one
  place to paste it and nothing else to choose. Never put it in the repository.
- **Give everything you must keep a safe home.** Some things cannot go in your secure
  store: it may refuse them, be full, or not exist. Some are not keys at all but are
  still too private for a public repository, such as an address or a private link. Do
  not leave any of these only on your own machine or in this chat, where the next
  session will not find them. Put them in a private file in the church's own storage,
  shared with nobody. A Google Drive file in the account you are signed in to is safe
  enough for most churches, because only someone who already has that account can open
  it. Tell the person what you stored and where. In `agent/decisions.md` write what is
  kept and the file's name, never the contents or the link.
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
| Install and run `uv` (Python)? | The kit's tools. |
| Download a recording from where the church keeps it (a podcast file, a YouTube video, a shared folder)? | Transcribing. |
| Run `ffmpeg`? | Trimming a recording or making a video from audio. |
| Open web pages in a browser, with the person able to sign in? | Setting up GitHub, and posting to YouTube, Spotify or Facebook. |

If something is missing, say what it means for them in plain words ("I can build your
sermon website, but I cannot post videos for you") and carry on with what you can do.
"What we have found with each agent", near the end of this page, lists problems we have
already met and how we got past them.

### Stage 2. Find out whether the church already has Sermon Kit

Ask: "Has anyone set up Sermon Kit for your church before, or is this the first time?"

- **It has one already.** Ask for its address on GitHub, or the address of the sermon
  website (the page footer or the church's GitHub organisation will lead you to it). Do
  not make a second copy. Get access to it (stage 3, last step), then read `AGENTS.md` and
  everything in `agent/`. `agent/flow.md` is how this church's work is done, written by
  the agent before you, and `agent/setup.md` lists what you must put back before you
  can do it: accounts, connections, keys, programs. Work through that list, and correct
  it wherever it turns out to be wrong. Tell the person what you found and ask what they want done.
  Then go to the stage that covers it.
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
   - your product's own GitHub connection, approved by the person for this one
     repository. Some ask the person to approve every single push. That is fine while
     they are in the chat, and it stops unattended work;
   - `git` on your machine, signed in through the browser by the person;
   - a fine-grained access token limited to this one repository, with permission to read
     and write its contents. Make it yourself in the browser once the person is signed
     in: their GitHub profile picture, **Settings**, **Developer settings**, **Personal
     access tokens**, **Fine-grained tokens**; resource owner: the church's
     organisation; only this repository; **Contents: Read and write**. Tell them in a
     sentence what it is: a key that lets you save files to this one repository and
     nothing else. Ask how long it should last. If it has an end date, tell them the
     date and that your work stops then unless a new one is made. Save the token
     yourself, straight into your product's secure store. If your store will not take
     it, keep it in a private file in the church's own storage, as described above. If
     it has to pass through the person, post it in the chat by itself with the one
     place to paste it. Never put it in the repository or
     in `agent/`.

Tell the person the address of their copy. It is theirs.

### Stage 4. Get the copy, and read its rules

1. Get the repository onto your machine (`git clone`, or your connector).
2. Read `AGENTS.md` at the top. It is the standing instruction for every session from now
   on, and its "Rules that must not be broken" are not optional.
3. In `tools/sermon-index`, run `uv sync`, then `uv run python -m sermons.check`. It
   should report 0 errors.
4. From now on, what you learn and decide goes in `agent/`, in the formats given in
   `agent/README.md`. The repository is public: nothing private is ever written there.

### Stage 5. Ask about the church, and choose how its sermons will be handled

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

Ways churches have used it, to suggest from:

| Idea | What the person does each week | What you do | Where it stands |
| --- | --- | --- | --- |
| **The website only.** The church already posts its sermons to a podcast or YouTube, and keeps doing so. | Nothing new. | Find the new sermon, transcribe it, summarize it, and publish its page on the sermon website. | Tested by us on about 470 sermons across three churches. |
| **You post it everywhere.** The person hands you the recording and a few details (title, speaker, passage). | Hands over the recording. Approves each post until they trust it. | Trim it, make a video from the audio if there is no video, write the descriptions from the sermon, post it to the places they choose (YouTube, Spotify, Facebook), then publish its page on the website. | Run from start to finish at one church, on 2026-12-13, with a person approving each post. See [Posting a sermon everywhere](publishing.md). |
| **The service is live-streamed to YouTube.** | Nothing, or approves. | Fetch the stream's recording, cut it to the sermon, level the sound, post the shorter version, and do with the original stream what the church wants. | Not yet run by us. |
| **There is a podcast, and they want video too.** | Nothing, or approves. | Take each new episode's audio, make a video from it, and post it to YouTube and Facebook. | Not yet run by us. |

These are starting points. A church's own way may take a piece from each, or be
something else. Each is made of the same small steps: get the recording, trim, level,
make a video, transcribe, write descriptions, post to a place, add to the website. If
what they describe can be built from those steps, you can do it. If part of it cannot be
done, or you are not sure, say so plainly and offer the nearest thing that can. For
anything we have not run ourselves, tell them it is new, go carefully, and do the first
one with them watching.

Whatever they choose, settle these as well, if you will be handling recordings or
posting:

- How will the recording and its details reach you each week? (Sent in the chat, put in a
  shared folder, a form.)
- Which places should it be posted to? Who can sign in to each?
- What should the video look like, if it is made from audio? Ask for an example of one
  they like, and the church's logo.
- Who says yes before something is posted? Begin with a person approving every post.
  They can drop that later.
- **How will you reach them each week?** Once set up, you may be working with nobody
  in the chat. If you can send and receive email, suggest approval by email: it reaches
  the person wherever they are, and the thread is a record of what was agreed.
  [Posting a sermon everywhere](publishing.md) has how to do it safely. Ask which
  address approvals will come from, and keep it in your own settings, never in the
  repository.

A church can start small and add to it. If they are unsure, suggest the website alone
first; posting can be taken over later without redoing anything.

**What not to ask about.** How the sermon website's own content is made is fixed by the
kit: the transcript, the summary, the topics and the timed sections come from the kit's
tools and their prompts, the same for every church. Do not ask the person to choose or
approve how those are done, and do not read the kit's rules back to them as a question.
Tell them what each sermon page will have, and move on. If they later dislike
something, [Fixing things](fixing-things.md) covers what can be changed. Ask about what
is theirs to decide: the look of the site, and anything you will make or post for them.

**Then write it down.** Write `agent/flow.md`: this church's steps, in order, in enough
detail that another agent could do the work from it. Record each choice in
`agent/decisions.md` with who made it. Read the flow back to the person in plain words
and ask if it is right.

### Stage 6. Set the church up

1. Fill in `church.toml`. Every setting is explained beside it. Set `[weekly] run_by` to
   `"agent"` and `[inference] provider` to `"agent"`: you do the weekly work and write
   the summaries, so no API key is needed.
2. Set `[source]` with care, because its name misleads. It means **where the church's
   sermons are already online**: a podcast feed or a YouTube playlist
   ([Where your sermons come from](sources.md)). The `sync` command reads that place and
   writes a record for each sermon it finds there.
   - **The church posts its own sermons and you build the website from them:** that
     place is where every sermon comes from. Run `sync` each week.
   - **You post the sermons:** you are where new sermons come from, not `[source]`.
     `[source]` is then where the past sermons are, for bringing them in once (stage 8),
     and the place the tools look to fill in a sermon's public links after you have
     posted it. Set it to the podcast feed or playlist you post to, and run `sync` only
     at the point [Posting a sermon everywhere](publishing.md) says to. Note this in
     `agent/flow.md`.
   - **Nothing is online yet:** the tools will not run until `[source]` names a real
     feed or playlist. Post the first sermon, then set `[source]` to the podcast feed or
     playlist it went to. This is a gap in the kit that we mean to close.
3. Make it look like their church: the name in the header, the logo and the colours
   ([The website](website.md)). Ask for the logo; take the colours from their website
   and show them the result.
4. Run `uv run python -m sermons.check`. Commit and push.
5. The website is now at `https://<organisation>.github.io/sermonkit/`. Give the person
   the link. An address of their own, such as `sermons.theirchurch.org`, is free if the
   church owns its domain; [Getting started](getting-started.md), step 5, has what to ask
   whoever manages it.

### Stage 7. One sermon, from start to finish, with the person watching

Do one sermon before anything else, so that both of you see the whole thing work.

- **Website only:** follow "What the agent does each week" in
  [Working with an AI agent](ai-agents.md), with one caution. The first `sync` writes a
  record for every sermon in the feed or playlist. Give it `--limit 1` the first time,
  and give `transcribe` `--limit 1` as well, so you do one sermon and not hundreds.
- **Posting everywhere:** follow [Posting a sermon everywhere](publishing.md), if there
  is a new recording to post. Often there is not one on the day of set-up. Do not post
  an old sermon again to practise. Do the website part with a sermon that is already
  online, rehearse the rest in stage 9, and do the first real week with the person
  watching.

Show the person the finished sermon page. Ask them to play it, click a sentence in the
transcript, and read the summary. Fix what they do not like and record it in
`agent/decisions.md`. Write the run's log in `agent/log/`.

### Stage 8. Past sermons

Ask whether they want their past sermons on the site. If so, follow
[Your existing sermons](backfill.md), and:

- Tell them first how long it will take. Time one sermon on your machine and multiply.
  On the slowest machine we have tried, an hour of preaching took about half an hour to
  transcribe; on a faster one, about a quarter of that.
- Do three, show them, and only then do the rest, in small batches, pushing after each.
- If your product limits how much you can do in a week, say how many sermons that allows.

### Stage 9. Rehearse the week, and look for what will trip you up

Set-up rarely ends on the day a new sermon arrives. Before you hand over, prove that
every part of `agent/flow.md` can be reached, without posting or changing anything
public. The person may not be technical, so finding trouble now is your job, not theirs.

**Go through the flow step by step and try each thing it depends on:**

- **Saving to the repository with nobody approving.** Push a small change (a line in
  `agent/log/`) the way you will each week. If a person had to press something, that
  step will stop you when they are not there. Fix it now (stage 3, step 5).
- **Every site you will post to.** Sign in to each one, including any you have not
  opened yet. Get as far as the page where an upload starts, and make sure you are
  acting as the church (its channel, its show, its Page) and not as a person. Stop
  there. Upload and post nothing.
- **Where the recording comes from.** Open the folder, form or feed. If recordings are
  large, fetch a large file from there, to be sure your tools allow the size.
- **How you reach the person.** If approvals go by email, send a test message and have
  them reply, and make sure you can read the reply.
- **The tools.** Run each command the flow uses on a real file: transcribing, `ffmpeg`,
  your own tools in `agent/tools/`, `check`.
- **Starting by yourself.** If you are meant to begin each week without being asked,
  show that you can: a schedule, a reminder, or whatever your product has.

**If a step needs someone to approve it in your app every time, plan to remove that.**
Some of your product's own connections show the person an approval card each time you
post or save, and cannot be told to stop. A card like that stops the whole week until
someone opens your app and presses it. For most churches that does not last: the person
who set you up may never open your app again, and nobody else has it. So do not leave
such a step in the weekly work and hope.

- Find every step in the flow that shows a card. Try each one; do not guess.
- For each, look first for a tool in the kit (`tools/`) that does the step without a
  card. If there is none, write a small tool of your own in `agent/tools/` that does
  that one step with a key limited to that one job
  ([Posting a sermon everywhere](publishing.md), "When a connection asks every time").
- Keep a card only where the person has told you, in so many words, that they want to
  press approve each week and will have your app to hand. Write that in
  `agent/decisions.md`.

This is about your product's cards. It is not about the church's own yes to a post,
which you still ask for in the way they chose.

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

Then test it. Read `agent/` as a stranger would, and ask: with this repository and this
person, and nothing from me, could another agent do next Sunday's sermon? Look for
these in particular:

- a file the work needs that exists only on your machine;
- a tool in `agent/tools/` that would not run from a fresh copy of the repository;
- a key that nobody could make again from what is written;
- an account in your name, or in one person's, that should be the church's;
- anything you are relying on remembering.

Fix each one, or write it in `agent/setup.md` and tell the person.

### Stage 10. Hand over

Tell the person, in a short message they can keep:

- the address of their sermon website, and of their copy on GitHub;
- what happens each week, and what, if anything, they do;
- how to ask for a correction ("the speaker on last Sunday's sermon is wrong");
- that everything about how the work is done, and what it depends on, is written in
  `agent/` in their copy, so another agent can take over if they ever change, or if
  you have to be set up again;
- anything from stage 9 that they will have to do again later, and when.

Make sure everything in `agent/` is pushed.

### What we have found with each agent

These are from our own runs. They go out of date; trust what you find on your own
machine over what is written here, and record what you find in `agent/decisions.md`.

**Meta's Muse, free account** (one sermon from a YouTube playlist done from start to
finish, 2026-12-12):

- `uv` was not installed. Installing it with `pip` worked.
- It cannot `git push`. It sends files through its GitHub connector, text files only, and
  the person approves each time. That is enough while the person is there: a week's
  sermon is a few small text files.
- For work with nobody watching, the connector's approval was in the way. At one church
  (2026-12-13) a fine-grained access token limited to the church's repository was
  needed as well, so that the week's files could be saved without a person. Treat this
  as a required part of setting Muse up, and test it in stage 9.
- The connector also has to be installed on the church's organisation with the
  repository selected, or saving fails with "Resource not accessible by integration".
  SSH to GitHub did not work from its machine at all.
- **A yes by email is not permission in the app.** Some of its built-in connections ask
  the person to approve in the app every single time, and cannot be told to stop asking:
  saving to GitHub, posting to a Facebook Page, moving a file in Google Drive. For a
  flow that runs with nobody there, each of those needs another route. At that church
  the agent wrote a small tool for each and keeps them in `agent/tools/`.
- Loading the Whisper model by name opened many downloads at once, and each one asked
  for approval. One plain download of the model file into the cache, then loading it
  offline, is the way.
- Copying text out of its browser did not work, and handing a code from the person to
  the agent failed more than once. Plan for keys and codes to be read and saved by the
  agent directly.
- Nothing outside can call it. To start when a form is submitted, a small script on the
  form emails the agent, and the agent also checks on a schedule in case the email is
  missed.
- **Posting sites:** Spotify for Creators signed in more reliably with the church
  account's password than with an emailed code. YouTube Studio can open on an identity
  with no channel and offer to create one; never create one, switch to the church's
  channel. The Facebook connection lists only Pages the connected profile has full
  control of, and the browser route into a Page failed repeatedly.
- Downloading from YouTube failed with a certificate error until the machine's proxy
  certificate was added to the certificate bundle inside the tool's `.venv` (yt-dlp does
  not read `SSL_CERT_FILE`).
- The Whisper model's normal download asked for approval again and again. Downloading the
  model's files once into the Hugging Face cache folder, then running offline, worked.
- Transcribing is slow but works: a 69-minute sermon took about 31 minutes with
  `large-v3-turbo` on the processor (`--device cpu`).

**Grok's bot, paid account** (55 whole services transcribed and summarized in batches of
five, 2026-12-12; one sermon posted to YouTube, Spotify and Facebook, 2026-12-13):

- About four times faster than Muse at transcribing.
- Its file tools would not move a file larger than about 100 MB. A large recording was
  fetched with `curl` from a shared link.
- Posting was done in its browser, with the person signing in and approving each post.

Other agents of the same kind should work. We have not tried them.

### If you are stuck

Stop, tell the person plainly what failed and what you tried, and record it in the run's
log. With their agreement, open an issue at
https://github.com/solafide-dev/sermon-kit/issues describing the problem and pointing at
the log in their repository. Put nothing private in the issue.
