# config/

This church's settings for each tool, one file a tool: `config/<tool>.toml`. The
website's are `config/sermon-index.toml`. A tool the church made for itself is called
with `custom-` in front, so its file is `config/custom-<name>.toml`.

A file named `config/<tool>.prompt.md` is a prompt of the church's own for a tool an
agent does, used in place of the tool's. Most churches have none.

A tool ships with defaults that suit most churches. A file here holds only what this
church sets differently, and what a tool had to ask the church (a podcast feed's
address, how the church's posts should sound). A tool with no file here runs on its
defaults.

- `uv run kit tools` lists every tool and whether it is set up.
- `uv run kit tool NAME` shows one tool's settings, what each means, where the value in
  force came from, and what set-up is still to do.
- `docs/settings.md` explains this folder and `church.toml`.

Everything here is public once it is pushed. Never write a password, a key, a sign-in
code, an email address, a phone number or a private link in these files. Keys go in
`.env` (which is never pushed) or in the machine's own environment.
