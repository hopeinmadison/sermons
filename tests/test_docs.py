"""The guides, checked against the kit they describe: every link leads somewhere, the
README lists every guide, and every command, tool, task and setting a guide names is one
the kit has."""

import re
import tomllib
from pathlib import Path

from kit import KIT, contracts, products, tools
from kit.cli import commands

# Each set of guides: a README with tables that list the guides in the docs/ beside it.
# Sermon Kit's own, and one for each product that ships with it.
SETS = [KIT, *sorted(p for p in (KIT / "products").iterdir() if (p / "product.toml").exists())]
PAGES = sorted([
    *(KIT / name for name in ("README.md", "AGENTS.md", "CHANGELOG.md")),
    *(KIT / folder / "README.md" for folder in ("agent", "branding", "config", "custom", "flows", "resources")),
    *(KIT / "flows" / "examples").glob("*.md"),
    *(page for home in SETS for page in (home / "docs").glob("*.md")),
    *(home / "README.md" for home in SETS[1:]),
])
GUIDES = sorted(page for home in SETS for page in (home / "docs").glob("*.md"))
LINK = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)\)")
FENCE = re.compile(r"^```.*?^```", re.S | re.M)


def anchors(page: Path) -> set[str]:
    """The anchor GitHub gives each heading of a page."""
    text = FENCE.sub("", page.read_text(encoding="utf-8"))
    out = set(re.findall(r'<a id="([^"]+)"></a>', text))  # anchors the reference pages write themselves
    for line in text.splitlines():
        if line.startswith("#"):
            words = re.sub(r"<[^>]+>|[`*]|\[([^\]]*)\]\([^)]*\)", r"\1", line.lstrip("#").strip()).lower()
            out.add(re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", words)))
    return out


def name_of(page: Path) -> str:
    return page.relative_to(KIT).as_posix()


def test_every_link_in_the_guides_leads_somewhere():
    broken = []
    for page in PAGES:
        for target in LINK.findall(FENCE.sub("", page.read_text(encoding="utf-8"))):
            if re.match(r"[a-z]+:", target):
                continue  # another website
            path, _, anchor = target.partition("#")
            other = (page.parent / path).resolve() if path else page
            if not other.exists():
                broken.append(f"{name_of(page)}: {target} is not there")
            elif anchor and other.suffix == ".md" and anchor not in anchors(other):
                broken.append(f"{name_of(page)}: {target} names a heading that is not on that page")
    assert broken == []


def test_each_readme_lists_every_guide_beside_it_once():
    for home in SETS:
        rows = re.findall(r"^\| \[([^\]]+)\]\(docs/([a-z0-9-]+)\.md\) \| (.+) \|$", (home / "README.md").read_text(encoding="utf-8"), re.M)
        listed = [name for _, name, _ in rows]
        beside = sorted(p.stem for p in (home / "docs").glob("*.md"))
        assert sorted(listed) == beside, f"{name_of(home / 'README.md')}'s tables and its docs/ do not hold the same guides"
        assert len(set(listed)) == len(listed)
        assert all(about.strip() for _, _, about in rows)


def test_every_product_has_guides_of_its_own():
    """A product is found by people who have never heard of the kit, so it has a front
    page and guides of its own, and is not written up inside the kit's."""
    for home in SETS[1:]:
        assert (home / "README.md").exists() and len(list((home / "docs").glob("*.md"))) > 1, home.name


def test_no_guide_is_named_for_an_agents_own_instruction_file():
    assert not {p.stem.lower() for p in GUIDES} & {"agents", "claude"}


def spans(page: Path) -> list[str]:
    """Each piece of code a page shows: a line of a fenced block, or a span in backticks."""
    text = page.read_text(encoding="utf-8")
    lines = [line for block in FENCE.findall(text) for line in block.splitlines()[1:-1]]
    return lines + re.findall(r"`([^`\n]+)`", FENCE.sub("", text))


def test_every_command_in_the_guides_is_one_the_kit_has():
    parser = commands()
    known = next(a for a in parser._actions if a.dest == "command").choices
    free = {"start", "use"}  # these pass on whatever the tool itself takes
    wrong = []
    for page in PAGES:
        if page.name == "CHANGELOG.md":
            continue  # it names the earlier version's commands too
        for span in spans(page):
            for found in re.finditer(r"uv run kit ([a-z]+)((?: +(?!uv run)[^#|;&]*)?)", span):
                command, rest = found.group(1), found.group(2)
                if command not in known:
                    wrong.append(f"{name_of(page)}: `uv run kit {command}` is not a command")
                    continue
                flags = {flag for action in known[command]._actions for flag in action.option_strings}
                for flag in re.findall(r"(?<![\w-])--[a-z][a-z-]*", rest):
                    if command not in free and flag not in flags:
                        wrong.append(f"{name_of(page)}: `uv run kit {command}` does not take {flag}")
    assert wrong == []


def test_every_tool_task_and_settings_file_a_guide_names_exists():
    every = {**tools.every(), **products.every()}
    wrong = []
    for page in PAGES:
        if page.name == "CHANGELOG.md":
            continue
        text = page.read_text(encoding="utf-8")
        for name in re.findall(r"config/([a-z0-9-]+)\.toml", text):
            if name not in every:
                wrong.append(f"{name_of(page)}: config/{name}.toml is for a tool or a product the kit does not have")
        for name in re.findall(r"\btool = \"([a-z0-9-]+)\"", text):
            if name not in every:
                wrong.append(f"{name_of(page)}: a flow step names the tool {name!r}, which the kit does not have")
        for name in re.findall(r"\btask = \"([a-z0-9-]+)\"", text):
            if name not in contracts.tasks():
                wrong.append(f"{name_of(page)}: names the task {name!r}, which the kit does not have")
    # Tools a guide makes up as its worked examples.
    examples = {"post-vimeo", "slide-by-book", "send-by-copy", "slide-church", "custom-"}
    assert [w for w in wrong if not any(f"{e}" in w for e in examples)] == []


def test_every_example_flow_in_the_guides_is_a_real_one():
    for page in PAGES:
        for name in re.findall(r"flows/examples/([a-z0-9-]+)\.(?:toml|md)", page.read_text(encoding="utf-8")):
            assert (KIT / "flows" / "examples" / f"{name}.toml").exists(), f"{name_of(page)} names flows/examples/{name}"


def test_settings_shown_in_toml_blocks_are_settings_of_the_tool_named_above_them():
    """A block that begins with a comment naming its file, `# config/<tool>.toml`, is
    checked as that tool's settings."""
    wrong = []
    for page in PAGES:
        for block in re.findall(r"^```toml\n(.*?)^```", page.read_text(encoding="utf-8"), re.S | re.M):
            first = re.match(r"# config/([a-z0-9-]+)\.toml\n", block)
            every = {**tools.every(), **products.every()}
            if not first or first.group(1) not in every:
                continue
            try:
                given = tomllib.loads(block)
            except tomllib.TOMLDecodeError as err:
                wrong.append(f"{name_of(page)}: a block for config/{first.group(1)}.toml is not valid TOML ({err})")
                continue
            wrong += [f"{name_of(page)}: {w}" for w in tools.settings_problems(every[first.group(1)], given, f"config/{first.group(1)}.toml")]
    assert wrong == []


def test_the_guides_do_not_keep_a_record_of_what_has_been_tested():
    """A reader should be able to take what a guide says as working. What is still to be
    proven is the maintainers' list, not a note in a guide or a line in a tool."""
    for page in PAGES:
        if page.name == "CHANGELOG.md":
            continue
        text = page.read_text(encoding="utf-8")
        for words in ("Where it stands", "Where this stands", "Not yet tested", "not yet been tested", "has not yet been run"):
            assert words.lower() not in text.lower(), f"{page.name}: {words!r}"
    for tool in tools.every().values():
        raw = tomllib.loads((tool.folder / "tool.toml").read_text(encoding="utf-8"))
        assert "tested" not in raw, f"tools/{tool.name}/tool.toml still has a 'tested' line"
