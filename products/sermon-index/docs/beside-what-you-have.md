# Add it beside what your church already does

Most churches already have a way of getting Sunday's sermon online. Often several people
have a hand in it: one records, one uploads, the office writes the description, and
somebody who left two years ago set up the accounts. It works, and nobody wants it
disturbed.

This guide is for someone who wants the sermon website and is not in charge of all that.
It adds the Sermon Indexer beside what the church does now, so that:

- **nobody changes how they post.** The sermons keep going up exactly as they do today;
- **you need nobody's password.** It reads what the public can already see;
- **nothing the church has is altered.** No post, description, feed or setting is
  touched;
- **it can be undone** by deleting one repository.

## How it stays out of the way

The Sermon Indexer needs sermon data, and [Sermon Kit](../../../README.md) makes it. Sermon Kit
can run a church's whole week, but here it is used for one small job, called the
`website` flow:

| Step | What it does | What it touches |
| --- | --- | --- |
| `import` | Reads the church's public podcast feed, or its public YouTube playlist, and begins a record for each sermon there. | Reads only. The same thing a podcast app does. |
| `fetch` | Downloads each recording to the computer doing the work, so that it can be transcribed. | Reads only. |
| `transcribe` | Turns the recording into a transcript. | Your computer. |
| `read` | Reads the transcript and writes a summary, topics and the passage. | Your computer, or your AI agent. |
| `publish` | Sends the sermon data to the website's own repository, and GitHub rebuilds the site. | The website's repository, and nothing else. |

Every step after the first works on a copy. The church's podcast host, its YouTube
channel and its main website never hear from the kit, apart from a download of each
recording, which is what any listener does.

## What you need, and what you do not

You need:

- **The address of the church's podcast feed, or of its YouTube playlist of sermons.**
  Both are public. A podcast's feed address is on its host's settings page, and most
  podcast directories show it. If you cannot find it, ask whoever uploads the sermons
  for "the RSS feed address", which is not a secret.
- **A free GitHub account** to hold the website. Make one for the church if you can
  (an organisation named for the church), so that it does not depend on you.
- **A computer to do the transcribing,** or an AI agent with one. Any computer works.
- **Something to read each transcript:** the AI agent you already use, or a free Gemini
  key.

You do not need:

- a login to the podcast host, to YouTube, to Facebook or to the church's website;
- anyone to post differently, name files differently or fill in a form;
- the church's domain. The site has a free address on GitHub from the first day, and
  the church's own address can come later, or never.

## Who to tell

Nothing here needs anyone's permission in a technical sense, since everything it reads
is public. Tell people anyway, before it is live:

- **A pastor or elder,** because it publishes a transcript of everything preached, and
  makes it searchable. Some churches want certain sermons left out
  (see "Leaving a sermon out" below).
- **Whoever posts the sermons,** so that they know their descriptions are being read,
  and are not surprised when you ask about one.

Show them the site at its GitHub address first. It is public only to someone who has
the address, and it is easy to take down.

## Set it up

With an AI agent, give it the message in [Start here](../../../docs/start.md) and say:
"We only want the sermon website, from what the church already posts. Change nothing
about how the church posts." The agent follows the same steps as below.

By hand, follow [Set up by yourself](../../../docs/by-yourself.md) as far as having the
church's copy of the kit on your computer, and then:

```sh
cp flows/examples/website.toml flows/website.toml
uv sync --extra transcribe        # add --extra gpu on a machine with an NVIDIA card
```

**For a podcast,** give the feed's address:

```toml
# config/import-podcast.toml
feed = "https://example.org/your-feed.xml"
# For a church with one regular preacher, when the episodes do not name one:
speaker = "John Smith"
```

**For a YouTube playlist,** change the first step of `flows/website.toml` to
`tool = "import-youtube"`, run `uv sync --extra youtube` as well, and give the playlist:

```toml
# config/import-youtube.toml
playlist = "https://www.youtube.com/playlist?list=..."
```

A podcast feed is the easier of the two. YouTube refuses requests for a video's audio
from GitHub's and other hosted machines, so a playlist has to be worked on from a home
or office connection.

**Name the website:**

```toml
# config/sermon-index.toml
title = "Grace Community Church Sermons"
url = "https://your-organisation.github.io/sermons"
listen_label = "Spotify"
listen_url = "https://open.spotify.com/show/your-show-id"
```

Then check it:

```sh
uv run kit flows          # "ready", or what is still needed
uv run kit flows write
uv run kit check
```

## Start with three sermons

```sh
uv run kit start website --limit 3     # three to begin with
uv run kit go                          # fetch and transcribe them
uv run kit next                        # says the reading is waiting, and for whom
```

Have the reading done (your agent does each `read` step, or `go` does them itself with a
Gemini key: [Settings](../../../docs/settings.md#who-answers-a-thinking-step)), then look at
the site on your own computer before anyone else sees it:

```sh
uv run kit build --no-pagefind
uv run python -m http.server -d dist 8000      # then open http://localhost:8000
```

When it looks right, [put it online](online.md) and show the people you told.
[A website from what you already post](../../../docs/website-from-posts.md), in Sermon Kit's
guides, then covers bringing in the rest of the back catalogue a batch at a time.

## Each week after that

```sh
uv run kit go --start
```

That looks for anything new in the feed or playlist and does every step a program can.
Run it whenever suits you, some time after the sermon usually goes up. If the upload is
late one week, nothing breaks: the sermon is picked up on the next run. With a podcast
feed and a Gemini key the whole thing can run on a timer with nobody there
([Running it on a schedule](../../../docs/on-a-schedule.md)).

## When what was posted is not quite right

You do not control the titles and descriptions, and you do not need to.

**The speaker and the passage** are read from the first lines of each description, in
forms like `John Smith - Matthew 12:15-21`. What cannot be found is left empty, never
guessed, and the reading step fills in the passage from the sermon itself when the
preacher names one.

**A wrong or missing detail** is put right on the website alone:

```sh
uv run kit set SERMON title "The Good Shepherd"
uv run kit set SERMON speaker "John Smith"
uv run kit set SERMON passage "John 10:1-18"
```

A person's word stands. A later import never replaces it, even when whoever posts the
sermon edits the description afterwards. So the website can be right without anyone
being asked to change what they wrote. If the same mistake comes up every week, that is
the time to mention it, kindly, to whoever writes the descriptions.

**A title like "Sunday Service, June 14"** can be replaced by the real title read from
the video's thumbnail: `title_from = "picture"` in `config/read-transcript.toml`.

**Something in the feed that is not a sermon** (an announcement, a trailer) gets a page
like any other. Hide it, as below.

## Leaving a sermon out

```sh
uv run kit set SERMON hidden true        # off the website
uv run kit set SERMON hidden false       # back again
```

A hidden sermon keeps its record, so the next import does not bring it back. To leave
out everything before a certain day, set `since = "2020-01-01"` in the import tool's
settings.

When a post is taken down or made private where it was posted, hide the sermon, or the
page will show a player that no longer plays.

## Keeping it out of people's way as it grows

- **Its own address.** The site lives at its own address
  (`your-organisation.github.io/sermons`, or later `sermons.yourchurch.org`). It is not
  a page inside the church's main website, so whoever looks after that site has nothing
  to install or maintain. A link to it is all the main site needs
  ([Putting it online](online.md)).
- **One job only.** The `website` flow has no step that posts anywhere. If the church
  later wants more of the week done for it, that is a decision for the people who post,
  and [Automate the whole week](../../../docs/automate-the-week.md) is where it starts.
- **Written down.** Everything about the set-up is in the repository: the settings in
  `config/`, the flow in `flows/`, and, when an agent runs it, what the agent learned in
  `agent/`. Someone else can take it over by reading it.
- **The church's, not yours.** Put the repository in a GitHub organisation that at
  least one other person from the church can sign in to.

## Undoing it

Delete the repository, or turn off GitHub Pages in its settings. The website is gone,
and nothing else changes, because nothing else was changed.
