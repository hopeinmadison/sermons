# Settings

A church's settings are in a few places, each for one kind of thing:

| Where | What it holds |
| --- | --- |
| `church.toml` | Who the church is, and how its pages and pictures look. |
| `config/<tool>.toml` | The church's settings for one tool, or for one product such as the website. One file each. |
| `config/<tool>.prompt.md` | A prompt of the church's own for a tool an agent does, in place of the tool's. Most churches have none. |
| `resources/<tool>/` | Files a tool's settings point at: a font, a background, example slides. |

Keys and passwords are in none of them. See "Keys" at the end.

Everything in these places is public once it is pushed. `uv run kit check` reads
them for the obvious private details (a key, an email address, a phone number, a link to
a private file) and reports each as an error.

## `church.toml`

The church itself. Every key is explained beside it in the file.

```toml
schema = 2

[church]
name = "Grace Community Church"        # required
location = "Springfield, Ohio"
url = "https://example.org"
timezone = "America/Chicago"           # required

[branding]
wordmark_bold = "Grace"
wordmark_plain = "Community Church"
theme = "classic"
```

- `[church]` is used by nearly every tool: the name goes on slides and in posts, the
  town is a hint for transcription, and the time zone decides a sermon's date.
- `[branding]` is the look of the website, and the colours a plain slide is drawn in.
  [Making it look like your church](../products/sermon-index/docs/look.md) goes through
  it.
- `schema` is the version of the file's layout. Leave it alone.

Nothing about any one tool belongs here. The kit stops with a plain message if it finds
a section it does not know.

## A tool's settings: three layers

Every tool comes with settings and a default for each, so a tool with nothing set runs
in a way that suits most churches. A value comes from three layers, the later one
winning:

1. **The tool's default,** in its own `tool.toml`.
2. **The church's setting,** in `config/<tool>.toml`.
3. **One step's setting,** in a flow: `with = { ... }` on that step.

So `config/` holds only what this church does differently, and a flow holds only what
one step does differently from the church's usual.

A product's settings work the same way, with the first two layers: the website's
defaults are in `products/sermon-index/product.toml`, and the church's are in
`config/sermon-index.toml`
([Every setting](../products/sermon-index/docs/settings.md)). A tool or a product the
church made for itself is called with `custom-` in front, so its settings are in
`config/custom-<name>.toml` ([Make your own](custom.md)).

```toml
# config/transcribe.toml
hint = "Preachers: John Smith, Daniel Okafor. Words: Heidelberg, sanctification."
```

```toml
# flows/live-stream.toml
[steps.read]
tool = "read-transcript"
after = ["transcribe"]
with = { whole_service = true }
```

### Seeing what is in force

```sh
uv run kit tools              # every tool, and whether it is set up here
uv run kit tool transcribe    # one tool
```

The second prints each setting, what it means, its value in force, and where that value
came from:

```
Settings in force:
  model = "large-v3-turbo"   [the tool's default]
      The Whisper model.
  hint = "Preachers: John Smith, Daniel Okafor."   [config/transcribe.toml]
      Extra words the model should expect, such as preachers' names ...
```

[The tools](tools.md) lists every tool's settings and defaults.

### Settings only the church can give

A few settings have no sensible default: a podcast feed's address, which places to write
posts for, how this church posts to YouTube. `uv run kit tool NAME` marks them
"(must come from the church)", and a tool with one still empty is "needs set-up" and
will not run. `uv run kit flows` lists every one a flow is waiting on.

### A setting that is a table

Some settings hold several values, such as the website's `bible`. Write only the lines
you want to change; the rest keep their defaults.

```toml
# config/sermon-index.toml
[bible]
display = "kjv"
display_name = "King James Version"
display_abbreviation = "KJV"
```

### Changing a setting for one run

`uv run kit use TOOL SERMON --name value` runs one tool on one sermon, outside any flow,
with the settings given:

```sh
uv run kit use transcribe latest --device cpu
uv run kit use slide-plain latest --background "#1d3557"
```

### Mistakes are caught

A setting the tool does not have, or a value of the wrong kind, is an error in
`uv run kit check`, and it names the file:

```
config/level-audio.toml: 'loudness' is not a setting of level-audio. Its settings: bitrate, peak, range, target.
```

## Set-up that someone has to vouch for

A tool lists the set-up it needs. A program can check most of it: whether ffmpeg is
installed, whether a setting is filled in, whether a key is there. Some of it only a
person can vouch for: that the agent has posted to YouTube once as a trial and the
church has seen it, or that this machine can push to the church's repository.

`uv run kit tool NAME` shows those as `TO CONFIRM`, with what to do. When it is so,
write it under `[setup]` in the tool's settings file:

```toml
# config/post-youtube.toml
how = "Through the agent's YouTube connection, on the church's channel. ..."

[setup]
trial_post = true
```

A set-up item waiting to be confirmed does not stop the tool from running, because the
trial is itself a run. `uv run kit check` keeps warning about it until it is confirmed.

## Who answers a thinking step

Three tools need a language model: `read-transcript`, `write-posts` and `read-picture`.
Each has two settings for who does the thinking:

| Setting | What it is |
| --- | --- |
| `answered_by` | `"agent"` (the default): the agent running the kit does the job itself. `"gemini"`: the kit sends the same job to Google's Gemini. |
| `model` | With Gemini, the model to ask (empty for the kit's usual one). With an agent, a label saved with the answer, such as the agent's own model name. |

With `"agent"`, no key is needed and nothing is sent anywhere by the kit. With
`"gemini"`, the step becomes one a program can do, so `uv run kit go` runs it with nobody
there. It needs a free key; see "Keys". A sermon is well inside the free tier's limits.

```toml
# config/read-transcript.toml
answered_by = "gemini"
```

The same job and the same checks apply either way.

## Shaping what an agent is asked

A tool an agent does comes with a **prompt**: the written description of the job, which
any agent follows. The kit's prompts are written to suit most churches. A church shapes
what its agent is asked in three ways, from the lightest to the heaviest. Use the
lightest that does what you need.

| | What you write | Where | Use it when |
| --- | --- | --- | --- |
| 1 | **A setting the prompt has a blank for.** | `config/<tool>.toml` | The tool already has a setting for it: the voice of the church's posts, how it posts to YouTube, its design language for slides. |
| 2 | **More instructions,** added after the tool's prompt. | `instructions = "..."` in `config/<tool>.toml` | The church wants something the settings cannot say: "never name a child", "always end with the service times". |
| 3 | **A prompt of the church's own,** in place of the tool's. | `config/<tool>.prompt.md` | The church wants the job itself described differently, and the first two cannot get there. |

`uv run kit tool NAME` says which of the three are in use for a tool, and
`uv run kit tool NAME --prompt` prints the prompt in force with whatever is added
after it.

### 1. A setting the prompt has a blank for

A prompt has blanks, written `$name`, and each is filled from the setting of that name.
The prompt of `write-posts` has the line "The church's voice: `$voice`", and the church
sets the voice:

```toml
# config/write-posts.toml
places = ["youtube", "facebook"]
voice = "Plain and warm. Two or three sentences. No emoji, no hashtags."
```

`uv run kit tool write-posts` lists "Settings written into it". This is the way the
tool was built to be changed, so it carries on working when the kit is updated and the
tool's prompt is improved.

### 2. More instructions

Every tool an agent does has the setting `instructions`. Whatever the church writes
there is given to the agent after the tool's own prompt, under the heading "For this
church":

```toml
# config/write-posts.toml
instructions = """
Never name a child or a person who was prayed for.
End the Facebook post with: Sundays at 10:30, 12 High Street.
"""
```

The tool's prompt is still given in full and still improves with updates. Because the
church's words come last, write them to add to the prompt or to narrow it, and say so
plainly when they are meant to overrule something in it ("Ignore the length given
above: write one sentence.").

A flow's step can give its own with `with = { instructions = "..." }`, for one step
alone.

### 3. A prompt of the church's own

Copy the tool's prompt and change the copy:

```sh
cp tools/write-posts/prompt.md config/write-posts.prompt.md
```

From then on the agent is given `config/write-posts.prompt.md` and not the tool's. The
blanks work in it as they do in the tool's: `$voice` is still filled from the setting,
`$church` is the church's name, and `$$` is a dollar sign. `instructions`, when set, is
still added after it. Delete the file to go back to the tool's prompt.

Two things do not change, whatever the prompt says:

- **What the agent hands back is still checked** against the task's contract. A prompt
  cannot make a tool give a piece its task does not give, or give one in another shape.
- **The material is the same:** the pieces of the sermon the task needs and uses.

### Using them together, and when the kit is updated

- The three stack. The prompt in force is the church's own if there is one and the
  tool's if not; its blanks are filled from the settings; `instructions` is added last.
- **A prompt of the church's own stops following the kit.** When an update improves the
  tool's prompt, or gives it a new setting with a new blank, the church's copy has
  neither until someone compares the two and brings the change across. After an update,
  compare `tools/<tool>/prompt.md` with `config/<tool>.prompt.md` for each prompt the
  church has replaced. [Updating](updating.md) lists this among the things to do.
- **A blank left out of the church's own prompt makes its setting do nothing.** If the
  copy no longer says `$voice`, changing `voice` changes nothing. Keep the blanks, or
  know which you dropped.
- **Say why.** Note in `agent/decisions.md` what the church asked for that led to
  `instructions` or to a prompt of its own, so that the next person or agent does not
  undo it.
- A tool the church made itself, in `custom/tools/`, has its prompt in its own folder.
  Change that file directly: it is the church's already
  ([Make your own](custom.md#a-job-for-the-agent)).

## `resources/`

Files a tool's settings point at, one folder a tool. A setting names the file, and the
tool looks for it in its own folder:

```toml
# config/slide-plain.toml
background_picture = "sanctuary.jpg"      # resources/slide-plain/sanctuary.jpg
font_bold = "Montserrat-Bold.ttf"         # resources/slide-plain/Montserrat-Bold.ttf
```

Keep pictures small, a few hundred kilobytes each: they travel with the repository, so
another machine or another agent has the same files to work from. Recordings never go
here.

## Keys

The kit itself uses one key, and only when a tool is set to `answered_by = "gemini"`:
`GEMINI_API_KEY`, free from [Google AI Studio](https://aistudio.google.com/apikey).

- **On your own machine,** put it in a file named `.env` at the top of the church's
  folder: `GEMINI_API_KEY=...`. That file is ignored by git and is never pushed.
  `.env.example` shows the form.
- **On GitHub,** make it a repository secret: Settings, Secrets and variables, Actions,
  New repository secret.
- **Anywhere else,** set it in the machine's environment.

Never write a key in `church.toml`, `config/`, a flow, or `agent/`.

Posting to YouTube, a podcast host or Facebook is done by the agent with its own
connections, so the kit holds no key for those. [Posting to places](publishing.md) has
how.

## Trying another church's folder

`KIT_HOME` points every command at another folder that holds a `church.toml`, `config/`,
`flows/`, `custom/` and `data/`, while the kit's own tools and code come from the copy
you run. It is for the
kit's maintainers and for trying a change against a copy of a church's data.

```sh
KIT_HOME=../another-church uv run kit check
```
