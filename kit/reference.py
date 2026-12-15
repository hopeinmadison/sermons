"""Write the reference guides that are read straight off the kit: `docs/tasks.md` (the
pieces of sermon data and the task contracts), `docs/tools.md` (every tool), and each
product's `docs/settings.md` (every setting it takes).

    uv run kit reference            write the pages
    uv run kit reference --check    say whether they are up to date, and change nothing

They are written from `contracts/`, each tool's `tool.toml` and each product's
`product.toml`, so they cannot drift from what the kit does. A test fails when they are
stale. Only what came with the kit is written up: what a church made for itself in
`custom/` is shown by `uv run kit tools`, `uv run kit tasks` and `uv run kit pieces`.
"""

from __future__ import annotations

import json

from . import KIT, contracts, products, tools

KEPT = {
    "record": "In the sermon's record.",
    "file": "In a file of its own in `data/`, which the record points to.",
    "work": "On the working machine only, in `work/<sermon>/`. Never in the repository.",
    "derived": "Nowhere: it is worked out from other pieces.",
}
SCOPE = {
    "sermon": "one sermon at a time",
    "start": "it begins sermons: each thing it finds gets a record",
    "collection": "every sermon it is run for, at once",
}
KIND = {
    "program": ("Tools that are code", "They run with no agent and no person: `uv run kit go` runs them."),
    "agent": ("Tools the agent does", "The kit writes the job (what to do, with what, and what to hand back), the agent does it and "
                                      "writes its answer, and the kit checks the answer against the task's contract before anything is saved."),
    "person": ("Tools a person does", "Something only a person can hand over."),
}


def _names(pieces, link: bool = True) -> str:
    known = contracts.pieces()
    return ", ".join(f"[{known[p].title.lower()}](#{p})" if link else known[p].title.lower() for p in pieces) or "nothing"


def _cell(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def tasks_page() -> str:
    pieces = {n: p for n, p in contracts.pieces().items() if not contracts.is_custom(n)}
    tasks = {n: t for n, t in contracts.tasks().items() if not contracts.is_custom(n)}
    out = [
        "<!-- Written by `uv run kit reference` from contracts/. Do not edit this page: change the contracts and run that again. -->",
        "",
        "# Pieces and tasks",
        "",
        "Everything the kit knows about a sermon is a **piece**: its title, its transcript, its picture, where it is posted. "
        "Each piece has one fixed shape. A **task** is one job done on a sermon, and its **contract** says which pieces it needs "
        "before it can run, which it uses when the sermon has them, and which it hands back. A **tool** does a task "
        "([the tools](tools.md)), and a **flow** puts tools in order ([flows](flows.md)).",
        "",
        "Three rules hold for every task:",
        "",
        "- **It never guesses.** A piece it cannot find comes back empty, and the sermon waits for another tool or a person.",
        "- **What it hands back is checked** against the piece's shape before it is saved. An answer that does not fit is refused, with the reason.",
        "- **A person's word stands.** A piece a person gave is not replaced by a tool's, unless changing that piece is the task's whole purpose (a levelled recording).",
        "",
        "This page is written from the files in `contracts/`. `uv run kit pieces` and `uv run kit tasks` print the same lists, "
        "with any pieces and tasks the church has made for itself: [make your own](custom.md).",
        "",
        "## The pieces of sermon data",
        "",
        "| Piece | Its name | What it is | Where it is kept |",
        "| --- | --- | --- | --- |",
    ]
    for piece in pieces.values():
        out.append(f"| <a id=\"{piece.name}\"></a>{_cell(piece.title)} | `{piece.name}` | {_cell(piece.about)} | {_cell(KEPT[piece.kept])} |")
    out += [
        "",
        "The exact shape of each piece is in `contracts/pieces/<name>.json`, and [the data format](data-format.md) shows a whole record.",
        "",
        "## The tasks",
    ]
    for task in tasks.values():
        doers = ", ".join(f"[{t.name}](tools.md#{t.name})" for t in tools.for_task(task.name)) or "none yet"
        out += ["", f"### {task.title}", "", f"`{task.name}`. {task.about}", "", f"- **Works on:** {SCOPE[task.scope]}."]
        if task.needs:
            out.append(f"- **Needs:** {_names(task.needs)}.")
        if task.uses:
            out.append(f"- **Uses when the sermon has them:** {_names(task.uses)}.")
        if task.gives:
            out.append(f"- **Gives:** {_names(task.gives)}.")
        if task.may_give:
            out.append(f"- **Gives when it is there to be found:** {_names(task.may_give)}.")
        if task.changes:
            out.append(f"- **Changes:** {_names(task.changes)}.")
        out.append(f"- **Tools that do it:** {doers}.")
    return "\n".join(out) + "\n"


def _tool_section(tool: tools.Tool) -> list[str]:
    task = tool.contract
    out = ["", f"### {tool.title}", "", f"`{tool.name}`. {tool.about}", ""]
    out.append(f"- **Task:** [{task.title}](tasks.md#{task.title.lower().replace(' ', '-')})." if task else f"- **Task:** {tool.task}.")
    for label, value in (("Works best for", tool.best), ("Cost", tool.cost)):
        if value:
            out.append(f"- **{label}:** {value}")
    if tool.takes:
        begins = tool.contract is not None and tool.contract.scope == "start"
        how = ("Given when a sermon is begun (`uv run kit start FLOW --name value`):" if begins
               else "Given when it is run:")
        out += ["", how, ""]
        for key, spec in tool.takes.items():
            out.append(f"- `--{key}`{' (required)' if spec.get('required') else ''}: {spec['about']}")
    if tool.settings:
        out += ["", f"Settings (the church's go in `config/{tool.name}.toml`):", "", "| Setting | What it is | Default |", "| --- | --- | --- |"]
        for key, spec in tool.settings.items():
            default = spec.get("default")
            shown = "none: the church gives it" if spec.get("required") and default in (None, "", [], {}) else f"`{json.dumps(default, ensure_ascii=False)}`"
            if len(shown) > 80:
                shown = "see `uv run kit tool " + tool.name + "`"
            out.append(f"| `{key}` | {_cell(spec['about'])} | {_cell(shown)} |")
    if tool.setup:
        out += ["", "Set-up:", ""]
        for item in tool.setup:
            out.append(f"- {item['what']}. {item.get('how', '')}".rstrip())
    return out


def tools_page() -> str:
    every = [t for t in tools.every().values() if not t.problems and not t.custom]
    out = [
        "<!-- Written by `uv run kit reference` from each tool's tool.toml. Do not edit this page: change the tool and run that again. -->",
        "",
        "# The tools",
        "",
        "A tool does one [task](tasks.md). Every tool has a name of its own, and a flow's step names the exact tool that does it. "
        "Each tool says what it does, where it works best, what it costs, the settings it has, "
        "and the set-up it needs before it can run. `uv run kit tools` lists them with whether each is set up here, and "
        "`uv run kit tool NAME` shows one with the settings in force.",
        "",
        "A tool's settings have defaults. A church changes one by writing it in `config/<tool>.toml`, and a flow's step can change "
        "it again for that step alone with `with = { ... }`. Files a tool needs from the church (a logo, a font, a design) go in "
        "`resources/<tool>/`. [Settings](settings.md) explains all three.",
        "",
        "A tool changes a sermon's data. What is made from the data for people to use, such as the website, is a "
        "**product**: `uv run kit products` lists them, and [how it works](how-it-works.md#a-product-is-made-from-the-data) says more.",
        "",
        "A church can make tools of its own in `custom/tools/`, called with `custom-` in front of their names: "
        "[make your own](custom.md).",
        "",
        "| Tool | Does | Who does it |",
        "| --- | --- | --- |",
    ]
    who = {"program": "code", "agent": "the agent", "person": "a person"}
    for tool in every:
        out.append(f"| [{tool.name}](#{tool.name}) | {_cell(tool.title)} | {who[tool.kind]} |")
    for kind, (heading, words) in KIND.items():
        mine = [t for t in every if t.kind == kind]
        if not mine:
            continue
        out += ["", f"## {heading}", "", words]
        for tool in mine:
            section = _tool_section(tool)
            section[1] = f"### <a id=\"{tool.name}\"></a>{tool.title}"
            out += section
    return "\n".join(out) + "\n"


def _default(spec: dict, name: str) -> str:
    default = spec.get("default")
    if spec.get("required") and default in (None, "", [], {}):
        return "none: the church gives it"
    shown = f"`{json.dumps(default, ensure_ascii=False)}`"
    return shown if len(shown) <= 80 else f"see `uv run kit tool {name}`"


def product_page(product: products.Product) -> str:
    pieces = contracts.pieces()
    out = [
        "<!-- Written by `uv run kit reference` from this product's product.toml. Do not edit this page: change product.toml and run that again. -->",
        "",
        "# Every setting",
        "",
        f"The settings of `{product.name}`. Each has a default. A church changes one by writing it in "
        f"`config/{product.name}.toml` at the top of its copy of Sermon Kit. `uv run kit tool {product.name}` shows the settings "
        "in force, and `uv run kit check` refuses a setting that is misspelt or has the wrong kind of value.",
        "",
        "| Setting | What it is | Default |",
        "| --- | --- | --- |",
    ]
    for key, spec in product.settings.items():
        out.append(f"| `{key}` | {_cell(spec['about'])} | {_cell(_default(spec, product.name))} |")
    if product.setup:
        out += ["", "## Set-up", ""]
        for item in product.setup:
            out.append(f"- {item['what']}. {item.get('how', '')}".rstrip())
    out += [
        "",
        "## The sermon data it reads",
        "",
        "It reads these pieces of each sermon's data, and changes none of them.",
        "",
        "| Piece | Its name | What it is |",
        "| --- | --- | --- |",
    ]
    for name in product.reads:
        out.append(f"| {_cell(pieces[name].title)} | `{name}` | {_cell(pieces[name].about)} |")
    return "\n".join(out) + "\n"


def pages() -> dict:
    found = {KIT / "docs" / "tasks.md": tasks_page(), KIT / "docs" / "tools.md": tools_page()}
    for product in products.every().values():
        if not product.custom and not product.problems:
            found[product.folder / "docs" / "settings.md"] = product_page(product)
    return found


def stale() -> list:
    return [path for path, text in pages().items()
            if not path.exists() or path.read_text(encoding="utf-8").replace("\r\n", "\n") != text]


def main(check: bool = False) -> int:
    old = stale()
    if check:
        for path in old:
            print(f"{path.relative_to(KIT).as_posix()} is out of date. Run `uv run kit reference`.")
        return 1 if old else 0
    for path in old:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(pages()[path], encoding="utf-8", newline="\n")
        print(f"wrote {path.relative_to(KIT).as_posix()}")
    if not old:
        print("The reference pages already match the kit.")
    return 0
