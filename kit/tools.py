"""Tools: the things that fulfil tasks.

A tool is a folder in tools/ with a tool.toml that says which task it fulfils, what kind
of thing does the work (a program, an agent following a description, or a person
handing something over), where it works best, what it costs, the settings it takes and
the set-up it requires. The folder's name is the tool's name, so no two tools share one.
A tool the church made for itself is a folder in custom/tools/, and is called by its
folder's name with "custom-" in front.

A tool's settings come from three places, the last one winning: the defaults in its
tool.toml, the church's config/<tool>.toml, and what one step of a flow gives it.

What an agent's tool asks of the agent can be shaped three ways, which add up: a setting
that fills a blank in the tool's prompt; the setting `instructions`, which every agent's
tool has, given to the agent after the prompt; and config/<tool>.prompt.md, a whole
prompt of the church's own that stands in for the tool's.
"""

from __future__ import annotations

import copy
import json
import importlib.util
import shutil
import sys
import tomllib
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from . import CONFIG, CUSTOM_PREFIX, RESOURCES, tool_folders
from . import contracts
from .settings import ConfigError, merge, secret

KINDS = ("program", "agent", "person")
NAME = r"[a-z0-9]+(?:-[a-z0-9]+)*"
SERVICES = ("gemini",)

# Settings every agent tool has when a language-model service may answer in its place.
_SERVICE_SETTINGS = {
    "answered_by": {
        "about": "Who answers: \"agent\" (the agent running the kit, which is also the language model) "
        "or a language-model service the kit calls itself (\"gemini\").",
        "default": "agent",
        "choices": ["agent", *SERVICES],
    },
    "model": {
        "about": "With a service, the model to ask. With an agent, a label saved with the answer.",
        "default": "",
    },
}

# A setting every agent's tool has: what this church adds to what the tool asks.
_AGENT_SETTINGS = {
    "instructions": {
        "about": "More for the agent to follow, in the church's own words, given after the tool's own prompt. "
        "For what the tool's other settings cannot say.",
        "default": "",
    },
}


@dataclass
class Tool:
    name: str
    folder: Path
    task: str
    kind: str
    title: str
    about: str
    best: str = ""
    cost: str = ""
    answer: str = "json"
    service: bool = False
    place: str = ""
    settings: dict = field(default_factory=dict)
    takes: dict = field(default_factory=dict)
    setup: list = field(default_factory=list)
    problems: list = field(default_factory=list)

    @property
    def contract(self) -> contracts.Task | None:
        return contracts.tasks().get(self.task)

    @property
    def custom(self) -> bool:
        return self.name.startswith(CUSTOM_PREFIX)

    @property
    def where(self) -> str:
        """The tool's folder, as a guide or a message names it."""
        return f"custom/tools/{self.folder.name}" if self.custom else f"tools/{self.folder.name}"


def _read(folder: Path, prefix: str = "") -> Tool:
    path = folder / "tool.toml"
    problems: list[str] = []
    called = prefix + folder.name
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as err:
        return Tool(called, folder, "", "", folder.name, "", problems=[f"tool.toml cannot be read ({err})."])
    if raw.get("name", folder.name) != folder.name:
        problems.append(f"'name' is {raw['name']!r} but its folder is {folder.name!r}. A tool's name is its folder's name"
                        + (f"; the kit puts {prefix!r} in front itself." if prefix else "."))
    for key in ("task", "kind", "title", "about"):
        if not raw.get(key):
            problems.append(f"missing '{key}'.")
    kind = raw.get("kind", "")
    if kind and kind not in KINDS:
        problems.append(f"'kind' is {kind!r}. Known: {', '.join(KINDS)}.")
    if raw.get("task") and raw["task"] not in contracts.tasks():
        hint = (f" A task of the church's own is named with {CUSTOM_PREFIX!r} in front: {CUSTOM_PREFIX + raw['task']!r}."
                if (CUSTOM_PREFIX + raw["task"]) in contracts.tasks() else " `uv run kit tasks` lists them.")
        problems.append(f"fulfils a task {raw['task']!r} that does not exist.{hint}")
    if raw.get("answer", "json") not in ("json", "text"):
        problems.append("'answer' should be \"json\" or \"text\".")
    settings = dict(raw.get("settings", {}))
    if kind == "agent" and raw.get("service"):
        settings = {**_SERVICE_SETTINGS, **settings}
    if kind == "agent":
        settings = {**settings, **{k: v for k, v in _AGENT_SETTINGS.items() if k not in settings}}
    for key, spec in settings.items():
        if not isinstance(spec, dict) or not spec.get("about"):
            problems.append(f"setting '{key}' needs an 'about' that says what it is.")
    takes = dict(raw.get("takes", {}))
    for key, spec in takes.items():
        if not isinstance(spec, dict) or not spec.get("about"):
            problems.append(f"'takes.{key}' needs an 'about' that says what it is.")
    setup = list(raw.get("setup", []))
    for item in setup:
        if not isinstance(item, dict) or not item.get("what") or not item.get("check"):
            problems.append("each [[setup]] item needs 'what' and 'check'.")
    if kind in ("program", "person") and not (folder / "tool.py").exists():
        problems.append("a program needs a tool.py beside its tool.toml.")
    if kind == "agent" and not (folder / "prompt.md").exists():
        problems.append("an agent tool needs a prompt.md beside its tool.toml: the description the agent follows.")
    return Tool(
        name=called, folder=folder, task=raw.get("task", ""), kind=kind,
        title=raw.get("title", folder.name), about=raw.get("about", ""), best=raw.get("best", ""),
        cost=raw.get("cost", ""), answer=raw.get("answer", "json"),
        service=bool(raw.get("service")), place=raw.get("place", ""), settings=settings,
        takes=takes, setup=setup, problems=problems,
    )


@lru_cache(maxsize=1)
def every() -> dict[str, Tool]:
    """Every tool, by name: the kit's own, then the church's, whose names begin "custom-"."""
    found: dict[str, Tool] = {}
    for base, prefix in tool_folders():
        if not base.is_dir():
            continue
        for folder in sorted(p for p in base.iterdir() if p.is_dir() and (p / "tool.toml").exists()):
            found.setdefault(prefix + folder.name, _read(folder, prefix))
    return found


def get(name: str) -> Tool:
    tool = every().get(name)
    if tool is None:
        raise ConfigError(f"there is no tool named {name!r}. `uv run kit tools` lists them.", "tools")
    return tool


def for_task(task: str) -> list[Tool]:
    return [t for t in every().values() if t.task == task]


# Settings ----------------------------------------------------------------------------


def config_path(name: str) -> Path:
    return CONFIG / f"{name}.toml"


@lru_cache(maxsize=None)
def config(name: str) -> dict:
    """The church's settings file for one tool, or {} when it has none."""
    path = config_path(name)
    if not path.exists():
        return {}
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as err:
        raise ConfigError(f"not valid TOML: {err}", f"config/{name}.toml") from None


def _fits(spec: dict, value) -> str:
    """What is wrong with a value for a setting, or "" when it fits."""
    if "choices" in spec and value not in spec["choices"]:
        return f"is {value!r}; it must be one of: {', '.join(map(str, spec['choices']))}."
    default = spec.get("default")
    kinds = {bool: "true or false", int: "a number", float: "a number", str: "text", list: "a list", dict: "a table"}
    if default is None or isinstance(value, type(default)):
        return ""
    if isinstance(default, (int, float)) and isinstance(value, (int, float)) and not isinstance(value, bool) and not isinstance(default, bool):
        return ""
    return f"should be {kinds.get(type(default), 'another kind of value')}."


def settings_problems(tool: Tool, given: dict, where: str) -> list[str]:
    out = []
    for key, value in given.items():
        if key == "setup" and where.startswith("config/"):
            continue
        spec = tool.settings.get(key)
        if spec is None:
            known = ", ".join(sorted(tool.settings)) or "none"
            out.append(f"{where}: '{key}' is not a setting of {tool.name}. Its settings: {known}.")
        elif wrong := _fits(spec, value):
            out.append(f"{where}: '{key}' {wrong}")
    return out


def settings_for(tool: Tool, step_with: dict | None = None) -> dict:
    """The settings in force: the tool's defaults, then the church's config, then the step's."""
    out = {key: copy.deepcopy(spec.get("default")) for key, spec in tool.settings.items()}
    # A table setting is merged key by key, so a church can change one line of it.
    out = merge(out, {k: v for k, v in config(tool.name).items() if k != "setup"})
    out = merge(out, step_with or {})
    if tool.place:
        out.setdefault("place", tool.place)
    return out


def resources(tool: Tool) -> Path:
    """The folder that holds files this church's config for the tool points at."""
    return RESOURCES / tool.name


# Set-up ------------------------------------------------------------------------------


def setup_state(tool: Tool, step_with: dict | None = None) -> list[dict]:
    """Each set-up item with whether it is done: True, False, or None when a program
    cannot tell and nobody has confirmed it. Settings that must come from the church and
    have no value are items too."""
    values = settings_for(tool, step_with)
    confirmed = config(tool.name).get("setup", {})
    items = []
    for key, spec in tool.settings.items():
        if spec.get("required") and values.get(key) in (None, "", [], {}):
            items.append({"what": f"The setting '{key}' is filled in", "check": f"setting:{key}", "done": False,
                          "how": f"Write it in config/{tool.name}.toml. It is: {spec['about']}"})
    declared = list(tool.setup)
    if tool.service and values.get("answered_by") == "gemini":
        declared.append({"what": "A Gemini key is available as GEMINI_API_KEY", "check": "secret:GEMINI_API_KEY",
                         "how": "Make a free key at aistudio.google.com and put it in .env, or in the machine's environment."})
    for item in declared:
        kind, _, arg = item["check"].partition(":")
        if kind == "program":
            done = shutil.which(arg) is not None
        elif kind == "python":
            done = importlib.util.find_spec(arg) is not None
        elif kind == "setting":
            done = values.get(arg) not in (None, "", [], {})
        elif kind == "secret":
            done = bool(secret(arg))
        elif kind == "file":
            done = (resources(tool) / arg).exists()
        elif kind == "confirm":
            done = True if confirmed.get(arg) else None
        else:
            done = None
        items.append({**item, "done": done})
    return items


def ready(tool: Tool, step_with: dict | None = None) -> bool:
    return not tool.problems and all(item["done"] for item in setup_state(tool, step_with))


@lru_cache(maxsize=None)
def _lacking(name: str, step_with: str) -> tuple[str, ...]:
    return tuple(f"Needed first: {item['what'].rstrip('.')}. {item['how']}" for item in setup_state(get(name), json.loads(step_with))
                 if item["done"] is False)


def lacking(tool: Tool, step_with: dict | None = None) -> list[str]:
    """Set-up the tool cannot run without: a program, a key, a file or a setting that is
    not there. Set-up that only a person can vouch for (a trial the church has seen) does
    not stop a run, since the trial is itself a run; `check` reports it until it is
    confirmed."""
    return list(_lacking(tool.name, json.dumps(step_with or {}, sort_keys=True)))


# Code --------------------------------------------------------------------------------


def module(tool: Tool):
    """The tool's tool.py, loaded as a package so it can import the files beside it
    (`from . import whisper`). None when the tool has no code."""
    path = tool.folder / "tool.py"
    if not path.exists():
        return None
    name = "kit_tool_" + tool.name.replace("-", "_")
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path, submodule_search_locations=[str(tool.folder)])
    loaded = importlib.util.module_from_spec(spec)
    sys.modules[name] = loaded
    try:
        spec.loader.exec_module(loaded)
    except BaseException:
        del sys.modules[name]
        raise
    return loaded


def prompt_path(tool: Tool) -> Path:
    """Where the prompt in force is: the church's own, config/<tool>.prompt.md, when it
    has written one, and the tool's otherwise."""
    own = CONFIG / f"{tool.name}.prompt.md"
    return own if own.exists() else tool.folder / "prompt.md"


def prompt(tool: Tool) -> str:
    return prompt_path(tool).read_text(encoding="utf-8")


def blanks(tool: Tool) -> list[str]:
    """The settings whose values are written into the tool's prompt (`$name` in it)."""
    import re

    try:
        text = (tool.folder / "prompt.md").read_text(encoding="utf-8")
    except OSError:
        return []
    named = set(re.findall(r"\$\{?([a-z_][a-z0-9_]*)", text))
    return [key for key in tool.settings if key in named]
