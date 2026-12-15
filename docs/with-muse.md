# Notes for Meta's Muse

For the agent. If you are Meta's Muse, read this page after stage 1 of
[Start here](start.md) and before you promise the person anything. It is what we have
found running Sermon Kit with Muse. It adds to Start here; it does not replace it.

**Where this stands.** One sermon was taken from a YouTube playlist to the website on a
free account (2026-12-12), and one church was set up for weekly posting, with every step
rehearsed and nothing yet posted for real (2026-12-13). Both were with the earlier
layout of the kit, before flows. Muse has not yet run this version, so the commands
below are this version's and the findings are from before it. Products change too.
Where what you find differs from this page, trust what you find, and write it in
`agent/hurdles.md`.

## What you can and cannot do

| | |
| --- | --- |
| Run the kit | Yes. `uv` was not installed; installing it with `pip` worked. |
| Transcribe | Yes, slowly: a 69-minute sermon took about 31 minutes on the processor. Set `device = "cpu"` in `config/transcribe.toml`. |
| Make a video, level, cut | Check that `ffmpeg` runs (stage 1). |
| Save to GitHub | Not with `git push`, and SSH to GitHub does not work at all. See "Saving to the repository". |
| Post to YouTube and a podcast host | In your browser, signed in as the church. |
| Post to a Facebook Page | Through your connection, with an approval each time, or with a small tool. See "Approval cards". |
| Be started from outside | No. Nothing outside can call you. See "Starting each week". |

## Approval cards

Your built-in connections ask the person to approve, in your app, every time you save
to GitHub, post to a Facebook Page, or move a file in Google Drive. They cannot be told
to stop asking. The church's yes by email does not satisfy them. Find these at set-up,
not on a Sunday: stage 9 of Start here says how, and what to do about each.

## Saving to the repository

The kit's own step for saving is the tool `push-to-github`, which runs `git push`. That
has not worked from Muse. What we found:

- Your GitHub connection sends text files only, and the person approves each save. That
  is enough while the person is with you, and it stops unattended work.
- The connection must be installed on the church's organisation with the repository
  selected, or saving fails with "Resource not accessible by integration".
- For work with nobody watching you need a fine-grained access token limited to the
  church's repository (stage 3 of Start here), and a way to use it that is not
  `git push`. Write a tool of the church's own for the task `publish-the-data` that
  sends the changed files through GitHub's programming interface with that token, and
  name it in the flow's last step in place of `push-to-github`
  ([Your own tool](contributing.md)). Treat this as a required part of setting up.
- Make sure your way of saving can also delete and rename a file, not only add one, and
  that it sends pictures (`data/pictures/`), which are not text.
- Try `git push` over HTTPS with the token first, all the same. If it works for you,
  use the kit's tool and write that in `agent/hurdles.md`.

## Keys and codes

- Text cannot be copied out of your browser by the person, and handing a sign-in code
  from the person to you has failed more than once. Read keys off the page yourself.
- Your secure store only takes a value the person types in, and gives your scripts a
  stand-in that is swapped for the real value when a request leaves your machine. That
  works for a key sent in a request header and for website sign-ins. It did not work
  for a value that sits in the address of a request.

## The transcription model

Loading the Whisper model by name opens many downloads at once, and each asks the person
for approval. Download the model's files once, in a single connection, into the Hugging
Face cache folder, then load it offline.

## Downloading from YouTube

Downloading failed with a certificate error until the machine's proxy certificate was
added to the certificate bundle inside the kit's `.venv` (yt-dlp does not read
`SSL_CERT_FILE`). The `.venv` is at the top of the repository, and it is made again by
`uv sync`, so note the fix in `agent/setup.md`.

## The thinking steps

You are the language model. Leave `answered_by = "agent"` on `read-transcript`,
`write-posts` and `read-picture`, and answer each job as
[Working with an AI agent](ai-agents.md) describes. No key is needed.

## Starting each week

Nothing outside can call you. What worked: a small script on the church's upload form
emails your mailbox when a recording is sent, and you also check on a schedule in case
the email is missed. A scheduled run that sends email with nobody there had not been
proven when this was written; prove it in stage 9.
