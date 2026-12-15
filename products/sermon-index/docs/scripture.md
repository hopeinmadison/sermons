# Scripture on the site

The site finds every Scripture reference in a sermon and makes each one something a
visitor can use:

- **On a sermon's page,** the passage it is preached from is shown in full, and every
  reference in the summary and the transcript can be clicked to read the passage
  without leaving the page.
- **Scripture read aloud** is tinted in the transcript, where the preacher's words match
  the text of a passage.
- **The Scripture index** lists every book of the Bible, the sermons preached from it,
  and every place a passage from it is mentioned, each link opening the sermon at that
  moment.

References are found afresh every time the site is built, in each sermon's details and
its transcript. Nothing about them is stored in the sermon data, so an improvement to how
they are found reaches every old sermon at the next build.

## The Bible that is shown

```toml
# config/sermon-index.toml
[bible]
display = "bsb"                          # products/sermon-index/bible/bsb.json
display_name = "Berean Standard Bible"
display_abbreviation = "BSB"
display_url = "https://berean.bible"
display_license = "public domain"
match = ["bsb", "kjv", "asv"]            # compared with the transcript to spot Scripture read aloud
```

- `display` is the translation whose text the site shows. `bsb` (Berean Standard
  Bible), `kjv` (King James Version) and `asv` (American Standard Version) come with
  the Sermon Indexer. All three are in the public domain.
- `match` lists the translations compared with the transcript to spot Scripture being
  read aloud. They are only compared, never shown. A preacher who reads from a
  translation close to one of these is matched; listing all three catches the most.

## A link to the translation your church reads

Many churches read from a translation that may not be republished. The site cannot show
its text, and it can link to it:

```toml
# config/sermon-index.toml
[bible.link]
label = "ESV"
url = "https://www.esv.org/{ref}/"       # {ref} becomes the reference, like "John+3:16"
note = "Due to licensing from Crossway, the ESV can't be shown here."
```

Each passage then has a link to read it there, with the note beside it. Leave `url`
empty for no link.

## Another Bible

Another Bible can be shown only if the church has the right to publish it. Do not add a
copyrighted translation without its publisher's permission, and never the ESV, whose
terms forbid it. This is a rule of the project and not only advice: copyrighted
translations are not stored, shown or processed.

A translation the church may publish is one file,
`products/sermon-index/bible/<name>.json`, in the same shape as the three that are
there, named by `display`.
