# custom/

What this church has made for itself, in the kit's own formats. Nothing in here is
replaced when the kit is updated.

| Folder | What goes in it | It is called |
| --- | --- | --- |
| `pieces/<name>.json` | A piece of sermon data of the church's own. | `custom-<name>` |
| `tasks/<name>.json` | A job the kit has no task for. | `custom-<name>` |
| `tools/<name>/` | A tool: for one of the kit's tasks done the church's way, or for a task of its own. | `custom-<name>` |
| `checks/<name>.toml` | A rule every sermon is held to by `uv run kit check`. | `custom-<name>` |
| `products/<name>/` | Something made from the sermon data, beside the website. | `custom-<name>` |

Make a folder when there is something to put in it. The kit puts `custom-` in front of
each name, so a flow names the tool in `tools/slide-church/` as `custom-slide-church`,
and its settings are `config/custom-slide-church.toml`.

`docs/custom.md` shows how each is made. `uv run kit check` checks everything here, and
`uv run kit tools`, `uv run kit tasks`, `uv run kit pieces`, `uv run kit checks` and
`uv run kit products` list it beside the kit's own.

Everything here is public once it is pushed. Never write a password, a key, a sign-in
code, an email address, a phone number or a private link in these files.
