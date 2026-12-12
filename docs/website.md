# The website

The Sermon Indexer builds the website from the files in `data/`. Nothing on it is edited
by hand; change a setting or a file, push, and it is rebuilt.

## What is on it

- **Home:** every sermon, newest first, with a search box that searches every word of
  every transcript.
- **A page per sermon:** the player, the summary, the topics, the Scripture it refers to,
  and the full transcript. Click a sentence to play from there. Click a Scripture
  reference to read the passage. **Save transcript as PDF** prints a clean copy.
- **Browse pages:** by book of the Bible, by topic, and by speaker. The Speakers page
  appears once more than one person has preached.
- **`latest.json`** at the top of the site, holding the newest sermon's title, date,
  speaker, passage, summary and address, for your church's own website to read.

Turn parts off in `[features]` in `church.toml`.

## Making it look like your church

All of this is `[branding]` in `church.toml`, plus files in your `branding/` folder. To
try things on your own computer, from `tools/sermon-index`:

```sh
uv run python -m sermons.build --no-pagefind
uv run python -m http.server -d ../../dist 8000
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

Cards suit a YouTube playlist, where every sermon has a picture.

### Going further

- `stylesheet = "custom.css"` loads a stylesheet of your own from `branding/`, after the
  built-in one. Use it for anything the settings do not reach.
- `templates = "branding/templates"` names a folder of replacement page templates. A file
  there with the same name as one in `tools/sermon-index/sermons/templates/` is used
  instead. A page you replace stops receiving improvements when you
  [update](updating.md), so prefer settings and CSS.

Do not edit anything inside `tools/`. An update would undo it or be blocked by it.

## Scripture on the site

References are found afresh at every build, in each sermon's details and transcript. The
passage text shown is the translation named in `[bible] display`: `bsb` (Berean Standard
Bible) or `kjv`, both public domain. Another Bible can be added as
`tools/sermon-index/bible/<name>.json` in the same format, if you have the right to
publish it. Do not add a copyrighted translation without its publisher's permission.

`[bible.link]` adds a link to read each passage on another website, such as your
translation's own.

## The footer credit

`[site] credit = false` removes the "Created with the Sermon Indexer" line.
