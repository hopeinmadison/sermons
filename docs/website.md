# The website

The tool `sermon-index`, the Sermon Indexer, builds the church's sermon website from the
files in `data/`. Nothing on the site is edited by hand. Change a setting or a sermon,
push, and GitHub rebuilds it within a few minutes.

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
- **`latest.json`** at the top of the site, for the church's own website to read: the
  newest sermon's `title`, `date`, `speaker`, `passage`, `minutes`, `summary`, `topics`
  and `url`, and `count`, the number of sermons.

### Which sermons are on it

A sermon has a page once it has a **title**, a **date** and **somewhere to play**, and is
not hidden. Everything else is shown when the sermon has it. So a sermon brought in from
a podcast has a page at once, with its player, and gains its transcript and summary when
those are made. `uv run kit show SERMON` says whether a sermon is on the website yet.

### Listening and watching

The page plays the sermon from wherever the church posted it; recordings are never
copied to the site. A sermon posted as audio and as video can be both listened to and
watched:

```toml
# config/sermon-index.toml
player = "audio"      # which the page shows first: "audio" or "video"
switch = true         # offer a button for the other
```

A visitor's choice is remembered by their browser for the next sermon they open.

## Its settings

In `config/sermon-index.toml`. `uv run kit tool sermon-index` shows them all.

| Setting | What it is |
| --- | --- |
| `title` | Required. The website's name, in the browser tab and in link previews. |
| `url` | Required. Its full public address, with no slash at the end. |
| `player`, `switch` | See "Listening and watching" above. |
| `listen_label`, `listen_url` | Where people follow the church's sermons, such as "Spotify" and the show's address. Shown as "Listen on Spotify" in the footer. Leave the address empty to hide it. |
| `credit` | `false` removes the line "Created with the Sermon Indexer tool from solafide.dev" from the footer. |
| `[bible]` | The Bible shown on the site. See "Scripture on the site". |

## Making it look like your church

The look is `[branding]` in `church.toml`, plus files in the `branding/` folder. To try
things on your own computer:

```sh
uv run kit build --no-pagefind
uv run python -m http.server -d dist 8000      # then open http://localhost:8000
```

### Start with a theme

```toml
[branding]
theme = "classic"
```

| Theme | Look |
| --- | --- |
| `classic` | Black header, blue accent, rounded corners. |
| `midnight` | Black and gold, dark on every device, engraved-style capitals. |
| `paper` | Light header, warm background, serif headings. |
| `bold` | Coloured header, square corners, condensed headings. |

Anything you set below is laid over the theme.

### Name, logo and icons

- `wordmark_bold` and `wordmark_plain` are the name in the header.
- `logo` is the file name of the header logo, in `branding/`. SVG or PNG. Leave it empty
  for no logo.
- A file in `branding/` replaces the built-in file of the same name: `favicon.svg`,
  `favicon.ico`, `apple-touch-icon.png` (180×180) and `share.png` (1200×630, the picture
  shown when a link is shared).

### Colours and fonts

`[branding.colors]` and `[branding.colors.dark]` set colours for light and dark mode.
Change `accent` first: links, buttons and highlights follow it. `band` is the header.
`[branding.fonts]` sets the heading and body fonts and the stylesheet that loads them (a
Google Fonts link works).

The plain slide (`slide-plain`) takes its background and accent from the same colours,
unless its own settings say otherwise.

### Shape and layout

```toml
[branding.style]
sermon_list = "cards"       # "rows" (compact text) or "cards" (a grid with pictures)
radius = "12px"             # roundness of boxes; "0px" for square
pills = "round"             # passage and topic labels: "round" or "square"
wordmark_case = "upper"     # "upper" or "normal"
heading_case = "upper"      # "upper" or "normal"
logo_height = "2rem"
width = "normal"            # "narrow", "normal" or "wide"
```

Cards suit a church whose sermons each have a picture: a slide, or a YouTube thumbnail.

### Going further

- `stylesheet = "custom.css"` loads a stylesheet of your own from `branding/`, after the
  built-in one. Use it for anything the settings do not reach.
- `templates = "branding/templates"` names a folder of replacement page templates. A file
  there with the same name as one in `tools/sermon-index/templates/` is used instead. A
  page you replace stops receiving improvements when you [update](updating.md), so
  prefer settings and CSS.

Do not edit anything inside `tools/sermon-index/`. An update would undo it or be blocked
by it.

## Scripture on the site

References are found afresh at every build, in each sermon's details and its transcript.
The passage text shown is the translation named by `display`:

```toml
# config/sermon-index.toml
[bible]
display = "bsb"                          # tools/sermon-index/bible/bsb.json
display_name = "Berean Standard Bible"
display_abbreviation = "BSB"
display_url = "https://berean.bible"
display_license = "public domain"
match = ["bsb", "kjv", "asv"]            # compared with the transcript to spot Scripture read aloud

[bible.link]
label = "ESV"
url = "https://www.esv.org/{ref}/"       # {ref} becomes the reference, like "John+3:16"
note = "Due to licensing from Crossway, the ESV can't be shown here."
```

- `bsb` (Berean Standard Bible), `kjv` and `asv` come with the kit. All three are in the
  public domain.
- `[bible.link]` adds a link to read each passage on another website, such as the
  translation the church reads from. Leave `url` empty for no link.
- Another Bible can be shown only if the church has the right to publish it. Do not add
  a copyrighted translation without its publisher's permission, and never the ESV, whose
  terms forbid it.

## How it gets published

`.github/workflows/site.yml` runs on every push to the church's repository: it runs
`uv run kit check`, builds the site, and publishes it to GitHub Pages. If the check
finds an error, nothing is published and the site stays as it was until the file is
fixed. The **Actions** tab on GitHub shows each run.

A run has two jobs. `build` checks the data and builds the site; `publish` puts the
built site up. When `build` fails, its log names the file to fix. When `build` passes
and `publish` fails, nothing is wrong with the church's files: GitHub did not take the
site that time. Open the run and choose **Re-run failed jobs**, which publishes what
was already built. Either way the site stays as it was until a run succeeds.

A flow's last step is usually `push-to-github`, so finishing a sermon publishes it.
Anything else that is pushed (a change to `church.toml`, a new logo) publishes too.

[Set up by yourself](by-yourself.md) has how to give the site an address of the
church's own.
