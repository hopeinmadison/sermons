# Putting it online

The website is plain files. Sermon Kit builds them from the sermon data, and GitHub
serves them for free. Nothing on the site is edited by hand: change a setting or a
sermon, push, and GitHub rebuilds it within a few minutes.

## Look at it on your own computer first

```sh
uv run kit build --no-pagefind
uv run python -m http.server -d dist 8000      # then open http://localhost:8000
```

The site is written to the folder `dist/`. `--no-pagefind` skips the search index, which
is quicker for a look; leave it off to try search. `dist/` is never pushed.

`uv run kit build` builds every product the church has, and
`uv run kit build sermon-index` builds this one alone.

## How it gets published

The church's copy of Sermon Kit comes with `.github/workflows/site.yml`. It runs on
every push to the church's repository: it runs `uv run kit check`, builds the site, and
publishes it to GitHub Pages. The **Actions** tab on GitHub shows each run.

Turn it on once, in the repository's **Settings**, **Pages**: under **Build and
deployment**, set **Source** to **GitHub Actions**.

A run has two jobs. `build` checks the data and builds the site; `publish` puts the
built site up.

- **When `build` fails,** its log names the file to fix. Nothing is published, and the
  site stays as it was.
- **When `build` passes and `publish` fails,** nothing is wrong with the church's files:
  GitHub did not take the site that time. Open the run and choose **Re-run failed
  jobs**, which publishes what was already built.

A flow's last step is usually `push-to-github`, so finishing a sermon publishes it.
Anything else that is pushed (a change to `church.toml`, a new logo) publishes too.

## The website's address

Without doing anything, the site is served at
`https://<owner>.github.io/<repository>/`. Put that in `url`:

```toml
# config/sermon-index.toml
url = "https://your-organisation.github.io/sermons"
```

To use the church's own address instead, such as `sermons.yourchurch.org`:

1. With whoever manages the church's domain, add a `CNAME` record for `sermons` pointing
   at `<owner>.github.io`. (On Cloudflare, set it to "DNS only".) That one record is all
   that is asked of them, and it does not affect the church's main website or its email.
2. In the repository's **Settings**, **Pages**, **Custom domain**, enter
   `sermons.yourchurch.org` and, once the certificate is ready, tick **Enforce HTTPS**.
3. Change `url` in `config/sermon-index.toml` to the new address, and push.

The address of each sermon's page ends with the sermon's id, which never changes once
the sermon is public. Moving from the GitHub address to the church's own changes the
first part of every address, so do it before the site is widely linked to if you can.

## Linking to it from the church's main website

The Sermon Indexer is a site of its own, so the main website needs nothing installed. It
needs a link.

- **A link in the menu** to the site's address is enough for most churches.
- **The newest sermon, shown on the main website.** The site publishes a small file,
  `latest.json`, at its top (`https://sermons.yourchurch.org/latest.json`). It holds the
  newest sermon's `id`, `title`, `date`, `speaker`, `passage`, `minutes`, `summary`,
  `topics` and `url`, and `count`, the number of sermons. Whoever looks after the main website
  can read it to show "This week's sermon" with a link.
- **A link to one sermon** is its page's address. Add `?t=` and a number of seconds
  (`.../sermon/2026-03-08-the-good-shepherd/?t=754`) to open it at that moment, as the
  site's own links do.

## Taking it down

Turn off GitHub Pages in the repository's settings, or delete the repository. The
sermons themselves are untouched where the church posted them.
