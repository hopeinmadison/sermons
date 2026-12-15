"""Read the church's own settings from church.toml (at the top of the church's repo, or
in KIT_HOME if set).

church.toml says who the church is and how it looks. Each tool's settings are in its own
file in config/ (see kit.tools). Code asks for the church's settings with `settings()`,
which reads the file once and checks it.
"""

from __future__ import annotations

import copy
import os
import tomllib
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from . import KIT, ROOT

CHURCH_TOML = ROOT / "church.toml"
SCHEMA = 2


class ConfigError(SystemExit):
    """A problem with a settings file. It is a SystemExit so a command prints the message
    and stops, without a traceback."""

    def __init__(self, message: str, where: str = "church.toml"):
        super().__init__(f"{where}: {message}")


# Keys a church must set. Everything else has a default below.
REQUIRED = ["church.name", "church.timezone"]

DEFAULTS = {
    "church": {"location": "", "url": ""},
    "branding": {
        "wordmark_bold": "",
        "wordmark_plain": "",
        "assets": "",
        "logo": "",
        "theme": "classic",
        "stylesheet": "",
        "templates": "",
        "style": {"sermon_list": "rows"},
        "colors": {"dark": {}},
        "fonts": {"stylesheet": ""},
    },
}

# Sections that were in church.toml before each tool had its own file in config/.
MOVED = ("weekly", "site", "source", "bible", "transcription", "inference", "summarize", "features")


def merge(defaults: dict, given: dict) -> dict:
    out = copy.deepcopy(defaults)
    for key, value in given.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = merge(out[key], value)
        else:
            out[key] = value
    return out


def lookup(data: dict, dotted: str):
    node = data
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    return node


def load(path: Path | str = CHURCH_TOML) -> dict:
    """Read and check church.toml. Raises ConfigError with a plain message on a problem."""
    path = Path(path)
    if not path.exists():
        raise ConfigError(f"{path} not found. Copy church.toml from the starter repo and fill in your church's details.")
    try:
        given = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as err:
        raise ConfigError(f"{path.name} is not valid TOML: {err}") from None

    schema = given.get("schema")
    old = [name for name in MOVED if name in given]
    if schema == 1 or (schema is None and old):
        raise ConfigError(
            "this file is in the earlier layout, where each tool's settings were kept here. "
            "Run `uv run kit migrate` to move them to config/ and bring the data up to date."
        )
    if schema is None:
        raise ConfigError(f"missing 'schema = {SCHEMA}' at the top of the file.")
    if schema != SCHEMA:
        raise ConfigError(f"schema {schema} is not supported; this version reads schema {SCHEMA}.")
    if old:
        raise ConfigError(
            f"[{old[0]}] does not belong in church.toml any more: a tool's settings are in "
            "config/<tool>.toml. See docs/settings.md."
        )
    for section in given:
        if section not in ("schema", "church", "branding"):
            raise ConfigError(f"unknown section [{section}]. church.toml holds [church] and [branding].")

    from .themes import LENGTHS, SERMON_LISTS, STYLE, THEMES

    theme = given.get("branding", {}).get("theme", "classic")
    if theme not in THEMES:
        raise ConfigError(f"unknown [branding] theme {theme!r}. Known: {', '.join(THEMES)}.")
    cfg = merge(merge(DEFAULTS, {"branding": THEMES[theme]}), given)
    for key, value in cfg["branding"]["style"].items():
        choices = SERMON_LISTS if key == "sermon_list" else STYLE.get(key)
        if choices is None and key not in LENGTHS:
            known = ", ".join(sorted([*STYLE, *LENGTHS, "sermon_list"]))
            raise ConfigError(f"unknown key '{key}' in [branding.style]. Known: {known}.")
        if choices is not None and value not in choices:
            raise ConfigError(f"[branding.style] {key} = {value!r} is not one of: {', '.join(choices)}.")
    for key in REQUIRED:
        value = lookup(cfg, key)
        if value is None or value == "":
            section, _, name = key.rpartition(".")
            raise ConfigError(f"missing required key '{name}' in [{section}].")
    try:
        ZoneInfo(cfg["church"]["timezone"])
    except (ZoneInfoNotFoundError, ValueError):
        raise ConfigError(
            f"[church] timezone {cfg['church']['timezone']!r} is not a time zone name such as America/Chicago."
        ) from None
    return cfg


@lru_cache(maxsize=1)
def settings() -> dict:
    """The settings from church.toml, read once per run."""
    return load()


def secret(name: str) -> str:
    """A key from the environment, or from .env for local runs: the church folder's .env,
    then the .env of the kit this code sits in, so one key serves every church tried with
    KIT_HOME. Never print what this returns."""
    value = os.environ.get(name, "")
    for env in (ROOT / ".env", KIT / ".env"):
        if value or not env.exists():
            continue
        raw = env.read_bytes()
        # PowerShell's `echo ... > .env` writes UTF-16; accept either encoding.
        text = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")
        for line in text.splitlines():
            key, _, found = line.partition("=")
            if key.strip() == name:
                value = found.strip().strip("\"'")
    return value
