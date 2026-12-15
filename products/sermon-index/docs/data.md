# The data it reads

The Sermon Indexer makes the website from the sermon data in the church's copy of
[Sermon Kit](../../../README.md): one small file for each sermon in `data/sermons/`, with its
transcript and picture beside it. It reads those files and never changes them. This page
says what it does with each part, for someone deciding what data is worth making, or
feeding the site from a system of their own.

## Which sermons are on the site

A sermon has a page once it has a **title**, a **date** and **somewhere to play**, and is
not hidden. Everything else is shown when the sermon has it.

So a sermon brought in from a podcast has a page at once, with its player, and gains its
transcript and summary when those are made. Nothing has to be finished for the site to
be worth looking at. `uv run kit show SERMON` says whether a sermon is on the website
yet, and why not when it is not.

## What each piece adds

| Piece of sermon data | What the site does with it |
| --- | --- |
| Title, date | Required. The page's heading and address, and where the sermon falls in every list. |
| Where it is posted (`places`) | Required: at least one place a page can play from. The players, and the links to open the sermon where it was posted ([Listening and watching](players.md)). |
| Speaker | Shown on the page and in lists. The Speakers page, once more than one person has preached. |
| Passage | Shown in full at the top of the page. Puts the sermon under its book in the Scripture index. |
| Topical | Marks a sermon that draws on several passages and is not preached from one, so that it is not filed under a single book. |
| Summary | The paragraph under the player, and the description shown when the page's link is shared. |
| Description | The words the church posted with the recording. Shown in the summary's place until the sermon has a summary. |
| Topics | The labels on the page, and the Topics pages. |
| Sections | The parts of a sermon that teach on a topic, with their times. A topic's page links to each part. |
| Transcript | The full text on the page, with a time on every sentence to play from. Search across every word. Every Scripture reference mentioned, and Scripture read aloud ([Scripture on the site](scripture.md)). **Save transcript as PDF**. |
| Picture | The card for the sermon in lists, and the picture shown when its link is shared. |
| Bounds | For a recording of a whole service: where the sermon begins and ends. The rest of the transcript is folded away. |
| Duration | The sermon's length in minutes. |
| Anything else, including pieces of the church's own | Shown when a [section of your own](sections.md) names it. |

[Every setting](settings.md#the-sermon-data-it-reads) lists the same pieces by the names
they have in the data.

The church's list of topics, `data/topics.json`, gives the Topics page its groups and
each topic its description.

## `latest.json`

Every build writes `latest.json` at the top of the site, for the church's main website
or anything else to read:

| Key | What it holds |
| --- | --- |
| `id` | The newest sermon's id. |
| `title`, `speaker`, `passage` | Its details. |
| `date` | Its date, written out: "March 8, 2026". |
| `minutes` | Its length, when that is known. |
| `summary`, `topics` | Its summary and topics. Until a summary has been written, the words the church posted with the recording stand in for it. |
| `url` | The address of its page. |
| `count` | How many sermons are on the site. |

## Where the data comes from

Sermon Kit's tools make it. The shortest route is the `website` flow, which reads a
podcast feed or a YouTube playlist the church already posts to
([Add it beside what your church already does](beside-what-you-have.md)). A church that
has Sermon Kit run more of its week gets the same data as a by-product.

A church with a system of its own can write the files itself. The format is plain JSON
and is written down in full in Sermon Kit's guide to
[the data format](../../../docs/data-format.md), and `uv run kit check` checks every file
against it before the site is built. The least a sermon needs is small:

```json
{
  "id": "2026-03-08-the-good-shepherd",
  "title": "The Good Shepherd",
  "date": "2026-03-08",
  "places": {
    "podcast": {"id": "episode-41", "url": "https://example.org/41", "audio": "https://example.org/41.mp3"}
  }
}
```

## What it never does

- It never changes a sermon's data. Making and correcting data is Sermon Kit's tools'
  work; the Sermon Indexer only reads.
- It never stores a recording. Pages play from where the church posted.
- It never shows a sermon marked hidden.
- It never shows the text of a copyrighted Bible translation.
