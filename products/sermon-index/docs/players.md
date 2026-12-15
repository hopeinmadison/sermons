# Listening and watching

A sermon's page plays the sermon from wherever the church posted it. Recordings are
never copied to the website, so the site stays small and free to host, and the church's
podcast host and YouTube channel still count every play.

## What a page can play from

Each sermon's data lists the places it is posted. A page can play from a place that has:

- **an audio address that plays directly,** which is what a podcast feed gives each
  episode. The page shows an audio player, with a link to open the episode where the
  church posted it;
- **a YouTube video.** The page shows the YouTube player.

A sermon with neither has no page yet. A place that is marked hidden, because the post
there was taken down or made private, is not played from.

## Audio first, or video first

A sermon posted as audio and as video can be both listened to and watched:

```toml
# config/sermon-index.toml
player = "audio"      # which the page shows first: "audio" or "video"
switch = true         # offer a button for the other
```

A visitor's choice is remembered by their browser for the next sermon they open. With
`switch = false` the page shows only the first.

Clicking a sentence of the transcript, a topic's section or a Scripture reference plays
from that moment in whichever player is showing.

## When the video is of the whole service

Some churches post the sermon by itself as audio, and leave the video as the live stream
of the whole service. The transcript's times are the sermon's, so the sermon's data
holds, for the video, how far into the service the sermon begins. The page adds that
when it plays the video, and a click on a sentence lands on the same words in either
player. Sermon Kit works this out when it cuts the sermon from the stream
([A sermon video out of the live stream](../../../docs/from-a-live-stream.md)).

## Where people follow your sermons

```toml
# config/sermon-index.toml
listen_label = "Spotify"
listen_url = "https://open.spotify.com/show/your-show-id"
```

The footer of every page then says "Listen on Spotify", with that link, and a sermon's
audio player says "Open on Spotify" beside its link. Leave `listen_url` empty to hide the
footer link.
