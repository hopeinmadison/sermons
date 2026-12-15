# Notes for xAI's GrokBot

For the agent. If you are GrokBot, from xAI, read this page after stage 1 of
[Start here](start.md) and before you promise the person anything. It is what we have
found running Sermon Kit with GrokBot. It adds to Start here; it does not replace it.

**Where this stands.** On a paid account: 55 whole services transcribed and summarized
in batches of five (2026-12-12), and one sermon posted to YouTube, Spotify and Facebook
and added to the website, with a person approving each post (2026-12-13). Both were with
the earlier layout of the kit, before flows. GrokBot has not yet run this version, and
no church has yet been set up from nothing with it by following Start here. Where what
you find differs from this page, trust what you find, and write it in
`agent/hurdles.md`.

## What we found

- Transcribing was about four times faster than on Meta's Muse.
- Your file tools would not move a file larger than about 100 MB. A large recording was
  fetched with `curl` from a shared link.
- Posting was done in your browser, with the person signing in and approving each post.
- Signing in to Facebook on a new machine asked the account's owner to approve on their
  own phone and to pass a passkey check themselves.

## The thinking steps

You are the language model. Leave `answered_by = "agent"` on `read-transcript`,
`write-posts` and `read-picture`, and answer each job as
[Working with an AI agent](ai-agents.md) describes. No key is needed.

## Whole services

The 55 services were each a recording of everything, not the sermon alone. In this
version that is the `whole_service` setting of `read-transcript`, which finds where the
sermon starts and stops, and the `cut-recording` tool, which trims to it.
[A sermon video out of the live stream](from-a-live-stream.md) shows both in a flow.
Neither has been run on a real service in this version, so check the first few by eye.
