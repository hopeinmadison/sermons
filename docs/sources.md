# Where your sermons come from

Sermon Kit reads your sermons from one place, set in `[source]` in `church.toml`: a
podcast feed or a YouTube playlist.

## Which to choose

If your sermons are in both places, use the podcast feed: everything can then run on
GitHub with nobody's computer involved. Choose YouTube if that is the only place they are,
or if you want video on the page.

## A podcast feed

```toml
[source]
type = "rss"
feed_url = "https://example.org/podcast/feed.xml"
listen_label = "Spotify"
listen_url = "https://open.spotify.com/show/your-show-id"
```

The website plays the audio straight from your podcast host. Your host shows the feed
address in its settings (in Spotify for Creators: Settings → Availability → RSS
distribution).

### Speaker and passage

They are read from the start of each episode's description. Write it like this and both
are picked up:

```
John Smith - Matthew 12:15-21
```

A summary of your own can follow on later lines. If a description has no passage, the
summary step works out the sermon's main passage from what was preached, or marks the
sermon as topical. If your church has one regular preacher, set `speaker` in `[source]`
and it fills in wherever a description names no one.

## A YouTube playlist

```toml
[source]
type = "youtube"
playlist = "https://www.youtube.com/playlist?list=PLxxxxxxxxxxxxxxxx"
speaker = ""
```

The website shows the video, and clicking the transcript moves the video to that moment.
Private, deleted, members-only, upcoming and live videos are skipped and tried again on
the next run. YouTube's own captions are not used: the audio is downloaded, transcribed
and deleted.

**The catch:** YouTube refuses requests for videos from GitHub's servers, and from other
hosting companies'. So finding and transcribing new videos has to happen on a home or
office internet connection. In practice someone runs one short job on their own computer
after each sermon ([Week to week without an agent](weekly.md)). An AI agent's computer is usually in a data
centre too, so expect the same limit there until you have tried it.

### When the video is the whole service

```toml
[features]
sermon_only = true
```

The summary step then finds where the sermon starts and ends in each recording. The page
opens the player at the sermon and shows the sermon's transcript, with the rest of the
service folded away and left out of search. If it gets one wrong, correct it in
`data/overrides.json` (times in seconds):

```json
{ "<sermon id>": { "sermon": { "start": 1680, "end": 4370 } } }
```

### When every video has the same title

Some churches name every video alike ("Sunday Service - June 14") and put the sermon's
real title in the thumbnail picture.

```toml
[summarize]
title_from = "image"
```

The summary step then reads the title from the picture. When the picture shows no sermon
title, the video's own title is tidied and used.
