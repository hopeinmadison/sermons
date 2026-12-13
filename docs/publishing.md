# Posting a sermon everywhere

How an AI agent takes one recording and posts it to YouTube, Spotify and Facebook, then
adds it to the sermon website. It is written for the agent doing the work.

**Where this stands.** This has been done from start to finish once, at one church, on
2026-12-13, by an agent with its own computer and browser, with a person approving each
post. Everything below comes from that run. The kit does not yet have tools for trimming
or for making the video; the agent wrote its own, and you will too, in `agent/tools/`.
Expect this guide to change as more churches run it.

The church's own version of these steps belongs in `agent/flow.md`. Where the church does
something differently from this page, follow the church.

## Before the first week

Settle these with the person, and record them in `agent/flow.md` and
`agent/decisions.md`:

- **How the recording and its details reach you.** The details are usually the title,
  the speaker and the passage.
- **Which places to post to,** and who can sign in to each.
- **Sign-in.** Posting is done in your browser, signed in as the church. Accounts that
  belong to the church, reached through a mailbox the church owns, are far easier than
  one person's own accounts: a personal account asks that person to approve each new
  sign-in on their own phone. Sign-in codes are read from the mailbox or typed by the
  person. They are never written down.
- **What the video looks like,** if it is made from audio: ask for one they like, and
  the logo. Show them a slide before you render anything.
- **The wording of each post.** Show a draft for each place and keep the one they
  approve as the pattern. The church's voice on Facebook is not its YouTube description.
- **Who approves.** Begin by stopping before every final Publish or Post button for a
  yes. A church can drop that, place by place, once it trusts the result.

## Each week

Write the run's log in `agent/log/` as you go, one step at a time. Before repeating any
step, read the log. A sermon must never be posted to the same place twice.

### 1. Get the recording

- Record the original file's name. It goes in the sermon record as `source_file`.
- A raw recording is large (about 280 MB for 33 minutes of WAV). Connector and file tools
  often refuse files that size. Fetching it with `curl` from a shared link worked. Do the
  work on your own machine; never ask to use the person's computer.

### 2. Trim to the sermon

- Transcribe the first few minutes and the last few to find where the sermon starts and
  ends (after the opening prayer's "Amen", before the closing prayer).
- Propose the cut to the person, with the sentences on each side of it, and wait for a
  yes.

### 3. Level the audio and make the video

- Level the audio to -16 LUFS (ffmpeg's `loudnorm`, two passes), and measure the result.
- If there is no video, make one from a single slide: title, passage and speaker in the
  church's style, 1920 by 1080.
- **Encode once for every place:** H.264, 30 frames a second, a keyframe at least every
  10 seconds, AAC audio at 192 kb/s, `+faststart`. Spotify rejects a video whose
  keyframes are 15 seconds or more apart and warns about a low frame rate, so a
  one-frame-a-second file that YouTube accepts has to be made again for Spotify.
- Give the person the finished video to look at before posting.

### 4. Transcribe, and write the descriptions

Do this before posting, from the trimmed audio, so the descriptions come from the sermon.

- Transcribe the whole sermon. Read it for stretches that are missing or garbled, and
  transcribe those again. Tell the person about any word you are unsure of, names above
  all.
- Write a subtitle file (`.srt`) from the transcript for YouTube.
- Write each place's description in the pattern the church approved. Add nothing the
  preacher did not say. Check any chapter times against the transcript.

### 5. Post

One place at a time, in the browser. Stop before the final button unless the church has
dropped approval for that place. When a post succeeds, write its link in the log at once.

**YouTube** (YouTube Studio)

- Make sure you are acting as the church's channel, not the signed-in person's own.
- The subtitles button is greyed out during the upload. Publish or save first, then add
  the `.srt` from the video's Subtitles page.
- YouTube's own checks take about ten minutes after upload.

**Spotify** (Spotify for Creators)

- It takes the video file, the same one as YouTube.
- It must finish processing before it will publish. Do the next place after it, not at
  the same time, if you have one browser.

**Facebook**

- Post the video from the church's Page, not from a person's profile. Facebook turns it
  into a Reel.
- Signing in on a new machine asked the account's owner to approve on their own phone
  and to pass a passkey check themselves. A Page admin account that belongs to the
  church avoids that.

### 6. Add it to the sermon website

- Write the sermon's record, transcript and summary in `data/`, in the format in
  [The data format](data-format.md). Put each place's link in the record's
  `published_to`, and the original file's name in `source_file`.
- Run `uv run python -m sermons.check`. Push when it reports 0 errors. The push publishes
  the page.
- Open the page and make sure it plays.

**A known fault, as of 2026-12-13.** The record's `youtube_id` is not kept when `sync`
next updates the record from the church's podcast feed, and the page then shows the
podcast audio instead of the YouTube video. Until that is fixed, also put the sermon's
`youtube_id` in `data/overrides.json`, under the sermon's id.

### 7. Finish

- Move the original recording to a "done" folder, or delete it, as the church chose.
- Finish the log: what was posted where, how long each step took, what went wrong.
- Tell the person, in a few sentences, what was posted and anything that looked wrong.
