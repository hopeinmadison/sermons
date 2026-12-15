# Sermon Indexer

A free website of every sermon your church has preached, where people can search every
word, read along as they listen, and find sermons by book of the Bible, topic and
speaker.

It is built from your church's sermon data and served as plain files, so there is no
server to run, no database, and nothing to pay for. Recordings are never copied: each
sermon plays from wherever your church already posted it.

The Sermon Indexer **ships with [Sermon Kit](../../README.md), and requires the data
Sermon Kit builds.** Sermon Kit is the free kit, also from
[solafide.dev](https://solafide.dev), that keeps a small file of everything known about
each sermon: its title, date, speaker and passage, its transcript, its summary and
topics, and where it is posted. The Sermon Indexer reads those files and makes the
website. It never changes them.

You do not have to use the rest of Sermon Kit to have the website. If your church
already posts its sermons and you only want this, read
[Add it beside what your church already does](docs/beside-what-you-have.md).

## What is on it

- **Home:** the newest sermons, and a search box that searches every word of every
  transcript.
- **A page for each sermon:** the player, the summary, the topics, the Scripture it
  refers to, and the full transcript. Click a sentence to play from there. Click a
  Scripture reference to read the passage. **Save transcript as PDF** prints a clean
  copy.
- **All sermons,** by year.
- **Scripture:** every book of the Bible, with the sermons preached from it and every
  place a passage from it is mentioned.
- **Topics:** each topic's page lists the sermons about it, and the parts of other
  sermons that teach on it, each link opening at that part.
- **Speakers,** once more than one person has preached.
- **Sections of your own** on each sermon's page, such as questions for small groups or
  a link to the handout.
- **`latest.json`,** for the church's main website to show the newest sermon.

## What it needs

- **Sermons that are already online somewhere:** a podcast, or YouTube. A page plays the
  sermon from there.
- **A free GitHub account** for the church. GitHub keeps the files and serves the
  website.
- **A copy of Sermon Kit,** which is where the sermon data lives and what builds the
  site. An AI agent can set it up and run it, or a person with a terminal can.

A sermon appears on the site as soon as it has a title, a date and somewhere to play.
The transcript, the summary, the topics and the Scripture index fill in as that data is
made. [The data it reads](docs/data.md) says what each piece of data adds to a page.

## Getting it

| You are | Read |
| --- | --- |
| Starting from nothing, with an AI agent to do the work | [Start here](../../docs/start.md), in Sermon Kit's guides. Tell the agent you want the website. |
| Someone who wants only the website, beside the way the church already posts | [Add it beside what your church already does](docs/beside-what-you-have.md) |
| Already using Sermon Kit | You have it. `uv run kit build` builds it, and the guides below change it. |

## The documentation

The same guides are published at
[solafide.dev/sermon-indexer](https://solafide.dev/sermon-indexer/).

### Getting started

| Guide | What it covers |
| --- | --- |
| [Add it beside what your church already does](docs/beside-what-you-have.md) | Having the website without changing how anyone posts, without anyone's passwords, and in a way that can be undone. |
| [Putting it online](docs/online.md) | Seeing the site on your own computer, how GitHub publishes it, the church's own address, and linking to it from the church's main website. |

### Making it yours

| Guide | What it covers |
| --- | --- |
| [Making it look like your church](docs/look.md) | Themes, the name and logo, colours, fonts, layout, and a stylesheet or page templates of your own. |
| [Listening and watching](docs/players.md) | Which player a page shows, the switch between audio and video, and where people follow your sermons. |
| [Scripture on the site](docs/scripture.md) | How references are found, the Bible that is shown, and a link out to another translation. |
| [Sections of your own](docs/sections.md) | Adding a section to every sermon's page that shows something your church keeps about its sermons. |

### Reference

| Guide | What it covers |
| --- | --- |
| [The data it reads](docs/data.md) | Which sermons are on the site, what each piece of sermon data adds to a page, and `latest.json`. |
| [Every setting](docs/settings.md) | Each setting in `config/sermon-index.toml`, with its default. |

## What it costs

Nothing. The site is plain files on GitHub Pages. Making the transcripts and summaries
it shows is Sermon Kit's work, which runs on a computer the church already has and is
built to cost nothing as well.

## Scripture text

The site shows passages from the [Berean Standard Bible](https://berean.bible), which is
in the public domain. The King James Version and the American Standard Version come
with it too. A link out to another translation's own website is a setting. Copyrighted
translations such as the ESV are not stored, shown or processed.

## Licence

MIT, as Sermon Kit is. Made by [solafide.dev](https://solafide.dev). If something does
not work as a guide says, please
[open an issue](https://github.com/solafide-dev/sermon-kit/issues).
