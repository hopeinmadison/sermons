# Updating

Your repository is your own copy of Sermon Kit, so later improvements do not arrive by
themselves. `CHANGELOG.md` at the top of the repository lists what changed in each
version and anything a church has to do. Read it before updating.

A person at a terminal can do this, and so can an AI agent: give it this page.

## Whose files are whose

Your files and the project's are kept apart so that an update cannot collide with them.

**Yours.** An update never changes these, and if git asks, keep your version:

- `church.toml`
- everything in `config/`, `data/`, `resources/`, `branding/`, `custom/` and `agent/`,
  except the `README.md` in each
- your flows: `flows/*.toml`, and the pages the kit writes for them (`flows/*.md` and
  `flows/README.md`)
- a schedule of your own: any file in `.github/workflows/` other than `site.yml`

**The project's.** An update replaces these, and if git asks, take the project's version:

- `kit/`, `contracts/`, `docs/`, `tests/`, `flows/examples/`
- `tools/` and `products/`, the kit's tools and its website
- `.github/workflows/site.yml`
- `AGENTS.md`, `README.md`, `CHANGELOG.md`, `LICENSE`, `pyproject.toml`, `uv.lock`,
  `.gitignore`, `.env.example`
- the `README.md` inside `agent/`, `config/`, `custom/`, `flows/`, `resources/` and
  `branding/`

If something of the project's did not suit your church and you changed it, an update
will collide with the change. That is why everything a church makes for itself goes in
`custom/` ([Make your own](custom.md)), and why a change the kit itself should have is
better asked for in [an issue](https://github.com/solafide-dev/sermon-kit/issues).

## Update

```sh
git remote add upstream https://github.com/solafide-dev/sermon-kit.git   # once
git fetch upstream
git merge upstream/main
```

If git reports a conflict, settle each file by the two lists above:

```sh
git checkout --ours church.toml                      # one of yours: keep yours
git checkout --theirs .github/workflows/site.yml     # one of the project's: take the project's
git add church.toml .github/workflows/site.yml
git commit
```

Then make sure it still works, before pushing:

```sh
uv sync
uv run kit check
uv run kit flows write
uv run kit build
```

`uv run kit check` reads everything and changes nothing. `uv run kit flows write` writes
your flows' pages again, in case a tool they use has changed. `uv run kit build` builds
the website into `dist/`; open `dist/index.html` and look at it. If the check says to
run `uv run kit migrate`, see "Moving from 0.2 to 0.3" or "Moving from the earlier
layout" below.

Then `git push`. The push rebuilds the website. If the run's `publish` job fails,
choose **Re-run failed jobs**
([Putting it online](../products/sermon-index/docs/online.md#how-it-gets-published)).

**If the church has a prompt of its own** (a file named `config/<tool>.prompt.md`),
compare it with the tool's after every update: `tools/<tool>/prompt.md` may have been
improved, and the church's copy does not follow it
([Settings](settings.md#shaping-what-an-agent-is-asked)).

**A tool of your own carries on as it was.** If the update brings a tool of the kit's
that does the same job, yours is still the one your flow names. Try the kit's with
`uv run kit use` and choose.

GitHub also offers **Sync fork** on your repository's page, which does the fetch and the
merge when nothing collides. It cannot run the checks or write your flows' pages again,
so the commands above are the way to update.

A copy made with "Use this template" instead of Fork shares no history with the project,
and needs `git merge upstream/main --allow-unrelated-histories` the first time.

## New settings

A new setting always has a default in its tool, so your `config/` files keep working as
they are. `uv run kit tool NAME` shows every setting a tool has, what each means, and
what is in force for your church. [The tools](tools.md) lists them all. When a setting a
tool cannot work without is missing, `uv run kit check` says which, and where to write
it.

## Moving from 0.2 to 0.3

Version 0.3 gave a church a folder of its own, `custom/`, for the tools and other things
it makes, and set the website apart from the tools as a product
([How it fits together](how-it-works.md)). A church on 0.2 that has made nothing of its
own has almost nothing to do; one that has written tools has them moved for it.

Expect `church.toml` and `config/sermon-index.toml` to collide in the merge, because the
comments in the kit's copies changed. They are yours: **keep yours**
(`git checkout --ours church.toml config/sermon-index.toml`, then `git add` them and
`git commit`).

```sh
git merge upstream/main
uv sync
uv run kit migrate --dry-run      # says what it would do
uv run kit migrate
uv run kit check
uv run kit build
```

| Before | After |
| --- | --- |
| A tool of the church's own was a folder in `tools/`, beside the kit's. | It is in `custom/tools/`, and it is called with `custom-` in front: `tools/slide-church/` is now `custom/tools/slide-church/`, the tool `custom-slide-church`. `migrate` moves the folder. |
| Its settings were `config/slide-church.toml`, its files in `resources/slide-church/`. | `config/custom-slide-church.toml` and `resources/custom-slide-church/`. `migrate` renames them. |
| A flow named it `tool = "slide-church"`. | `tool = "custom-slide-church"`. `migrate` changes the church's flows, and the notes in sermons' records of which tool filled a piece. |
| The website was the tool `sermon-index`, in `tools/sermon-index/`, and "build the website" was a task. | It is the product `sermon-index`, in `products/sermon-index/`. Its settings are still `config/sermon-index.toml`, and `uv run kit build` still builds it. `migrate` corrects any path to `tools/sermon-index/` in `church.toml` and `config/sermon-index.toml`. |

What it leaves to you:

- **Code in a tool of your own that names its own folder** (`tools/slide-church/...`)
  or reads `resources/slide-church/` by name needs the new path. `job.resources` is
  already right.
- **A folder in `tools/` with code and no `tool.toml`** is moved to `custom/tools/` and
  named. It is not a tool until it has one; if the kit has no task for what it does, give
  it a task of its own ([Make your own](custom.md#a-task)).
- **A flow step that built the website** (`tool = "sermon-index"`) has to go: delete the
  step, and take it out of any `after`. `uv run kit check` names the flow.
- **Page templates of your own** copy from `products/sermon-index/templates/` now.
- **An agent's notes** in `agent/` that name `tools/<name>/` should be corrected, and
  the agent told the tool's new name.

Sermon ids, the data's format and every address on the website are unchanged.

## Moving from the earlier layout

Version 0.2 rearranged the kit around tasks, tools and flows
([How it fits together](how-it-works.md)). A church set up before it has its settings in
one long `church.toml`, its summaries in `data/summaries/`, and a workflow that gathered
sermons on a schedule. One command moves it.

1. **Merge the update,** as above. Expect `church.toml` to collide: **keep yours**
   (`git checkout --ours church.toml`). It is the old one, and the next step reads your
   settings out of it. If `.github/workflows/site.yml` collides, take the project's.
2. **See what would change:**

   ```sh
   uv sync
   uv run kit migrate --dry-run
   ```

3. **Do it:**

   ```sh
   uv run kit migrate
   ```

4. **Check, build and look,** then commit and push:

   ```sh
   uv run kit check
   uv run kit build
   git add -A
   git commit -m "Move to the new layout"
   git push
   ```

It can be run again safely. A sermon that has already been moved is left alone.

### What it does

| Before | After |
| --- | --- |
| `church.toml` held every setting. | `church.toml` keeps `[church]` and `[branding]`, with your comments. Each tool's settings go to `config/<tool>.toml`: the website's, the import from your feed or playlist, the transcriber's, the reader's. Only what you had changed from the defaults is written. |
| A sermon's summary, topics and sections were in `data/summaries/<id>.json`. | They are in the sermon's own record, and `data/summaries/` is removed. |
| Corrections were in `data/overrides.json`. | Each is applied to its sermon as a person's word, which no tool replaces, and the file is removed. |
| A record had `audio_url`, `youtube_id`, `published_to` and the like. | Where a sermon is posted is under `places` in its record ([the data format](data-format.md)). |
| Nothing said what filled a piece. | Each piece notes whether a person, a program or an agent gave it. What came from your feed or playlist is noted as the import's, and summaries as the reader's, with the model that wrote them. |
| A transcript had every number on a line of its own. | One sentence to a line. The words and times are the same. |
| The weekly job was described in settings. | It is a flow, `flows/website.toml`, with a page beside it. Every sermon is on that flow, and one that already has its transcript and summary is marked as having finished it. |

Sermon ids do not change, so every address on your website stays the same.

### What it tells you, and leaves to you

- **The schedule is gone.** GitHub used to look for new sermons on a clock. The kit no
  longer ships a schedule: GitHub rebuilds the website when something is pushed, and
  nothing else. [Running it on a schedule](on-a-schedule.md) has the ways to start the
  work, one of which is GitHub on a clock again.
- **`agent/flow.md` is no longer read.** If your agent kept one, the flow in `flows/` is
  the job now. Have the agent write those steps into a flow with you
  ([Your own flow](your-own-flow.md)), move what it says about each tool into `config/`,
  and delete the file.
- **`agent/tools/` has moved.** A tool your agent wrote now lives in `custom/tools/`, in
  a folder of its own with a `tool.toml` ([Make your own](custom.md)).
- **A correction for a sermon that no longer exists** is dropped, and named.
- **Page templates of your own** in `branding/` were written for the earlier website. The
  folder they copy from is now `products/sermon-index/templates/`, and the pages have
  changed; compare yours with the new ones
  ([Making it look like your church](../products/sermon-index/docs/look.md)).

The first time you run a flow afterwards, read
[A website from what you already post](website-from-posts.md): the import has a `since`
setting that keeps it to sermons from a given day on, which matters if your feed or
playlist holds more than you have on the website.
