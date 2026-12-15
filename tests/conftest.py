"""What the tests share.

`church` is a church's folder made fresh for one test. The kit works out its paths when it
is first imported, so the fixture points KIT_HOME at the new folder and imports the kit
again; a test reaches the freshly imported modules through the fixture (`church.records`,
`church.flows`) and a tool's code with `church.tool("make-subtitles")`.

Tests of plain functions that touch no files import the kit in the ordinary way.
"""

from __future__ import annotations

import importlib
import json
import shutil
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent

CHURCH_TOML = '''schema = 2

[church]
name = "Grace Chapel"
location = "Springfield, Ohio"
timezone = "America/Chicago"
'''

TOPICS = [
    {"group": "Knowing God", "topics": [
        {"name": "Grace", "about": "God's undeserved favour.", "synonyms": ["mercy"]},
        {"name": "Prayer", "about": "Why and how we pray.", "synonyms": []},
    ]},
]

SEGMENTS = [
    [0.0, 4.0, "Good morning, church."],
    [4.5, 9.0, "Turn with me to John 10."],
    [70.0, 75.0, "The shepherd knows his sheep."],
    [140.0, 146.0, "And his sheep know his voice."],
    [200.0, 204.0, "Let us pray."],
]


def _forget_the_kit() -> None:
    for name in [n for n in sys.modules if n == "kit" or n.startswith(("kit.", "kit_tool_", "kit_product_", "kit_check_"))]:
        del sys.modules[name]


def tool(name: str):
    """A tool's own code (its tool.py), loaded the way the kit loads it."""
    from kit import tools

    return tools.module(tools.get(name))


def tool_file(name: str, file: str):
    """Another code file of a tool or a product, beside its tool.py or product.py:
    tool_file("sermon-index", "build")."""
    from kit import products

    if name in products.every():
        package = products.module(products.get(name)).__name__
    else:
        package = tool(name).__name__
    return importlib.import_module(f"{package}.{file}")


class Church:
    def __init__(self, home: Path):
        self.home = home

    def __getattr__(self, name: str):
        return importlib.import_module(f"kit.{name}")

    def tool(self, name: str):
        return tool(name)

    def tool_file(self, name: str, file: str):
        return tool_file(name, file)

    def write(self, where: str, text: str) -> Path:
        path = self.home / where
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        return path

    def flow(self, name: str, text: str):
        self.write(f"flows/{name}.toml", text)
        return self.flows.get(name)

    def own_tool(self, name: str, toml: str, code: str = "", prompt: str = "") -> None:
        """A tool of the church's own, in custom/tools/. It is called custom-<name>."""
        self.write(f"custom/tools/{name}/tool.toml", f'name = "{name}"\n' + toml)
        if code:
            self.write(f"custom/tools/{name}/tool.py", code)
        if prompt:
            self.write(f"custom/tools/{name}/prompt.md", prompt)
        self.tools.every.cache_clear()

    def sermon(self, sermon_id: str = "2026-03-08-the-good-shepherd", flow: str = "", transcript: bool = False, **pieces) -> dict:
        """A sermon's record, saved. Pieces given here are a person's word."""
        record = {"id": sermon_id, "title": "The Good Shepherd", "date": "2026-03-08", **pieces}
        if flow:
            record["flow"] = {"name": flow, "steps": {}}
        self.records.save(record)
        if transcript:
            self.records.put(record, "transcript", {"model": "test", "duration": 204.0, "segments": SEGMENTS}, by="tool", tool="transcribe")
            self.records.save(record)
        return record

    def kit(self, *args: str, capsys=None) -> tuple[int, str]:
        """Run a kit command in this church. Returns its exit code and what it printed."""
        try:
            self.cli.main([str(a) for a in args])
        except SystemExit as stop:
            code = stop.code if isinstance(stop.code, int) else (1 if stop.code else 0)
            said = "" if isinstance(stop.code, int) or stop.code is None else str(stop.code)
        else:
            code, said = 0, ""
        printed = capsys.readouterr().out if capsys else ""
        return code, printed + said


@pytest.fixture
def church(tmp_path, monkeypatch):
    home = tmp_path / "church"
    (home / "data").mkdir(parents=True)
    (home / "church.toml").write_text(CHURCH_TOML, encoding="utf-8")
    (home / "data" / "topics.json").write_text(json.dumps(TOPICS), encoding="utf-8")
    (home / "data" / "kit.json").write_text('{"format": 2}', encoding="utf-8")
    monkeypatch.setenv("KIT_HOME", str(home))
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    _forget_the_kit()
    yield Church(home)
    _forget_the_kit()


needs_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
                                  reason="ffmpeg is not installed")
