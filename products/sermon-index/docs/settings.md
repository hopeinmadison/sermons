<!-- Written by `uv run kit reference` from this product's product.toml. Do not edit this page: change product.toml and run that again. -->

# Every setting

The settings of `sermon-index`. Each has a default. A church changes one by writing it in `config/sermon-index.toml` at the top of its copy of Sermon Kit. `uv run kit tool sermon-index` shows the settings in force, and `uv run kit check` refuses a setting that is misspelt or has the wrong kind of value.

| Setting | What it is | Default |
| --- | --- | --- |
| `title` | The website's name, shown in the browser tab and in link previews. | none: the church gives it |
| `url` | The website's full address, such as https://sermons.example.org. | none: the church gives it |
| `player` | For a sermon that can be both listened to and watched, which the page shows first: "audio" or "video". | `"audio"` |
| `switch` | For a sermon that can be both listened to and watched, offer a button that changes to the other. | `true` |
| `listen_label` | The name of where people follow the church's sermons, such as "Spotify" or "YouTube". Shown as "Listen on ..." in the footer and "Open on ..." beside a sermon's audio player. | `""` |
| `listen_url` | The address that goes with listen_label. Leave empty to hide the footer link. | `""` |
| `credit` | Show the line "Created with the Sermon Indexer tool from solafide.dev" in the footer. | `true` |
| `bible` | The Bible shown on the site, and the ones used to spot Scripture read aloud. 'display' names a file in products/sermon-index/bible/ and must be public domain or licensed for this use (never the ESV); 'display_name', 'display_abbreviation', 'display_url' and 'display_license' credit it; 'match' lists the translations compared with the transcript, which are never shown; 'link' is an optional link to read a passage elsewhere, with 'label', 'url' ({ref} becomes the reference, like "John+3:16") and 'note'. | see `uv run kit tool sermon-index` |
| `blocks` | Sections of the church's own on each sermon's page, each showing one piece of the sermon's data. Each is a table with 'title' (the heading), 'piece' (the piece it shows: text, a list, a link as {url, label}, or a list of links) and 'after' (the part of the page it follows: "player", "scripture", "summary" or "transcript"; "summary" when left out). A sermon without the piece does not get the section. | `[]` |

## The sermon data it reads

It reads these pieces of each sermon's data, and changes none of them.

| Piece | Its name | What it is |
| --- | --- | --- |
| Title | `title` | The sermon's title, as the church words it. |
| Date | `date` | The day the sermon was preached, in the church's time zone. |
| Somewhere to play it | `plays_at` | True when at least one place can be played from: an audio address, or a YouTube id. |
| Speaker | `speaker` | Who preached. |
| Passage | `passage` | The Scripture passage the sermon is preached from. |
| Topical | `topical` | True when the sermon draws on several passages and is not preached from one. |
| Summary | `summary` | A short general write-up of what the sermon teaches, from the transcript only. |
| Description | `description` | The church's own words about the sermon, as it was posted. |
| Topics | `topics` | What the sermon as a whole is about, from the church's topic list. |
| Sections | `sections` | Stretches of the sermon that teach on a topic, with their times. |
| Transcript | `transcript` | What was said, as timed sentences. |
| Picture | `picture` | The sermon's picture: a slide or a thumbnail. |
| Where the sermon is | `bounds` | Where the sermon starts and stops inside a longer recording, in seconds of the transcript. |
| Length | `duration` | How long the sermon runs, in seconds. |
| Places | `places` | Where the sermon is posted: one entry for each place. |
