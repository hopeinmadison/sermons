# Week to week without an agent

This page is for a church with no AI agent doing the weekly work. With one, see
[Working with an AI agent](ai-agents.md). [Ways to run it](setups.md) compares the two.

How each new sermon gets onto the site depends on two settings in `church.toml`: where
your sermons come from (`[source]`) and who does the weekly work (`[weekly] run_by`).

| Your sermons are | `run_by` | What happens each week |
| --- | --- | --- |
| A podcast feed | `"actions"` | Nothing for you to do. GitHub does it. |
| A YouTube playlist | `"actions"` | Someone runs one short job on their own computer. |
| Either | `"agent"` | An AI agent does it. See [Working with an AI agent](ai-agents.md). |

## A podcast feed: nothing to do

Upload the sermon to your podcast as usual. GitHub checks the feed on Sunday afternoon and
once a day. For each new sermon it transcribes, summarizes, checks and publishes.

To hurry it along, open the **Actions** tab of your repository, choose **Gather sermons
and publish the site** and press **Run workflow**.

The schedule is near the top of `.github/workflows/site.yml`, written in UTC, and suits US
Central time. Change the `cron` lines to suit yours. It is the one part of that file that
is yours to edit.

Worth knowing:

- Each run handles up to three new sermons, and does nothing if more than five are
  waiting. A bigger pile belongs in [a first run on your own computer](backfill.md).
- If a summary fails (the free Gemini quota ran out, say), the sermon is published without
  one and the next run tries again.
- A push to the repository only checks the data and rebuilds the site. It never
  transcribes or summarizes, so editing files cannot use up your Gemini quota.
- GitHub pauses scheduled workflows in a repository with no activity for 60 days, and
  emails you first. A weekly sermon keeps it awake.

## A YouTube playlist: one short job

YouTube does not let GitHub's servers fetch videos
([Where your sermons come from](sources.md)), so once the video is up, someone runs this
on a computer set up as in [Your existing sermons](backfill.md):

```sh
git pull
cd tools/sermon-index
uv run python -m sermons.sync
uv run python -m sermons.transcribe
uv run python -m sermons.summarize
uv run python -m sermons.check
cd ../..
git add data
git commit -m "Add this week's sermon"
git push
```

The push publishes it. If you leave out the summarize line and have a `GEMINI_API_KEY`
secret set on GitHub, the next scheduled run writes the summary instead.

## If a sermon does not appear

1. **Actions** tab: did the last run succeed? Open it and read the step that failed.
2. Is the sermon in the feed or playlist yet, and public?
3. Run the steps above on your own computer. The messages there say what is wrong.

For a sermon that appears but is wrong, see [Fixing things](fixing-things.md).
