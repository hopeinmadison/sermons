# Updating

Your repository is your own copy of Sermon Kit, so later improvements do not arrive by
themselves. `CHANGELOG.md` at the top of the repository lists what changed in each
version and anything a church has to do. Read it before updating.

A person at a terminal can do this, and so can an AI agent: give it this page.

## Whose files are whose

Your files and the project's are kept apart so that an update cannot collide with them.

**Yours.** An update never changes these, and if git asks, keep your version:

- `church.toml`
- everything in `config/`, `data/`, `resources/`, `branding/` and `agent/`, except the
  `README.md` in each
- your flows: `flows/*.toml`, and the pages the kit writes for them (`flows/*.md` and
  `flows/README.md`)
- tools of your own: any folder in `tools/` that did not come with the kit
- a schedule of your own: any file in `.github/workflows/` other than `site.yml`

**The project's.** An update replaces these, and if git asks, take the project's version:

- `kit/`, `contracts/`, `docs/`, `tests/`, `flows/examples/`
- the kit's own tools in `tools/`
- `.github/workflows/site.yml`
- `AGENTS.md`, `README.md`, `CHANGELOG.md`, `LICENSE`, `pyproject.toml`, `uv.lock`,
  `.gitignore`, `.env.example`
- the `README.md` inside `agent/`, `config/`, `flows/`, `resources/` and `branding/`

If something of the project's did not suit your church and you changed it, an update
will collide with the change. That is why a church's own tool goes in a folder of its
own ([Your own tool](contributing.md)), and why a change the kit itself should have is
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
the website into `dist/`; open `dist/index.html` and look at it. If the check says the
data is in an earlier format, see "Moving from the earlier layout" below.

Then `git push`.

GitHub also offers **Sync fork** on your repository's page, which does the fetch and the
merge when nothing collides. It cannot run the checks, and we have not tried it on a
church's repository. Use the commands above until someone has.

A copy made with "Use this template" instead of Fork shares no history with the project,
and needs `git merge upstream/main --allow-unrelated-histories` the first time.

## New settings

A new setting always has a default in its tool, so your `config/` files keep working as
they are. `uv run kit tool NAME` shows every setting a tool has, what each means, and
what is in force for your church. [The tools](tools.md) lists them all. When a setting a
tool cannot work without is missing, `uv run kit check` says which, and where to write
it.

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
   git commit -m "Move to Sermon Kit 0.2"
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
- **`agent/tools/` has moved.** A tool your agent wrote now lives in `tools/`, in a folder
  of its own with a `tool.toml` ([Your own tool](contributing.md)).
- **A correction for a sermon that no longer exists** is dropped, and named.
- **Page templates of your own** in `branding/` were written for the earlier website. The
  folder they copy from is now `tools/sermon-index/templates/`, and the pages have
  changed; compare yours with the new ones ([The website](website.md)).

The first time you run a flow afterwards, read
[A website from what you already post](website-from-posts.md): the import has a `since`
setting that keeps it to sermons from a given day on, which matters if your feed or
playlist holds more than you have on the website.

### Where this stands

The whole update, the merge and then the move, has been rehearsed on copies of three
churches' repositories (22, 247 and 374 sermons), with the website built from each
afterwards. In all three the only file the merge asked about was `church.toml`.

Two of the three, the churches with 22 and 247 sermons, have since been moved for
real, by the steps on this page. For each, the check found no errors, the push rebuilt
its website on GitHub, and every page that was there before is there now at the same
address. On a sermon's page the only change was the player's wrapper. The third has
been rehearsed only.

At the second of them GitHub refused to publish the site that had just been built,
which is how the website's workflow came to build and publish in two jobs
([The website](website.md#how-it-gets-published)). If the `publish` job fails after
your push, choose **Re-run failed jobs**.
