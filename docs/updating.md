# Updating

Your repository is your own copy of Sermon Kit, so later improvements do not arrive by
themselves. `CHANGELOG.md` at the top of the repository lists what changed in each
version and anything you need to do. Read it before updating.

Your files and the project's are kept apart so that updates are easy:

- **Yours:** `church.toml`, everything in `data/`, everything in `branding/`, what your
  agent wrote in `agent/`, and the schedule in `.github/workflows/site.yml`.
- **The project's:** everything in `tools/` and `docs/`, and `AGENTS.md`, `README.md`,
  `CHANGELOG.md` and `agent/README.md`.

If you have only changed your own files, an update cannot collide with them.

## On GitHub

On your repository's page, press **Sync fork**, then **Update branch**. If GitHub says
there are conflicts, do it on a computer instead.

## On a computer

```sh
git remote add upstream https://github.com/solafide-dev/sermon-kit.git   # once
git fetch upstream
git merge upstream/main
```

git asks you to settle any file changed on both sides. Use the two lists above: keep your
version of your files and the project's version of its files. A person or an AI agent can
do this; give the agent those lists.

Then check it still works before pushing:

```sh
cd tools/sermon-index
uv sync
uv run python -m sermons.check
uv run python -m sermons.build
```

## New settings

New settings have defaults, so an older `church.toml` keeps working. If one is required,
the build says so in plain words. `tools/sermon-index/church.example.toml` always shows
every setting; compare yours with it to see what is new.

## Older copies

A copy made before the project was rearranged into `tools/`, or made with "Use this
template" instead of Fork, needs `--allow-unrelated-histories` on the first merge, and the
steps under that version in `CHANGELOG.md`.

Updating with "Sync fork" has not been tested on a real church's repository yet.
