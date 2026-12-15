"""Checks of the church's own: rules `uv run kit check` holds every sermon to, beside the
kit's.

A check is a file in custom/checks/, <name>.toml, and is called custom-<name>:

    title = "Every sermon has a passage"
    about = "We preach through books, so a sermon with no passage is a mistake."
    level = "error"            # "error" stops the website being published; "warning" does not
    sermons = "public"         # "public": those on the website. "all": every record
    since = "2026-01-01"       # optional: only sermons dated on or after this day
    needs = ["passage"]        # pieces each sermon must have

    [shape.title]              # optional: more that a piece must fit, as JSON Schema
    maxLength = 60

For a rule those cannot say, a <name>.py beside it with `def check(record) -> list[str]`
returns a line for each thing wrong with one sermon. A check reads; it never changes a
record.
"""

from __future__ import annotations

import importlib.util
import tomllib
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from jsonschema import Draft202012Validator

from . import CUSTOM, CUSTOM_PREFIX
from . import contracts, records

FOLDER = CUSTOM / "checks"
KEYS = ("name", "title", "about", "level", "sermons", "since", "needs", "shape")


@dataclass
class Check:
    name: str
    path: Path
    title: str = ""
    about: str = ""
    level: str = "error"
    sermons: str = "public"
    since: str = ""
    needs: tuple[str, ...] = ()
    shape: dict = field(default_factory=dict)
    code: Path | None = None
    problems: list = field(default_factory=list)

    @property
    def where(self) -> str:
        return f"custom/checks/{self.path.name}"


def _read(path: Path) -> Check:
    check = Check(name=CUSTOM_PREFIX + path.stem, path=path)
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as err:
        check.problems.append(f"cannot be read ({err}).")
        return check
    if raw.get("name", path.stem) != path.stem:
        check.problems.append(f"'name' should be {path.stem!r}, the file's name. The kit puts {CUSTOM_PREFIX!r} in front itself.")
    for key in raw:
        if key not in KEYS:
            check.problems.append(f"has '{key}', which a check does not have. It has: {', '.join(KEYS[1:])}.")
    check.title, check.about = str(raw.get("title", "")), str(raw.get("about", ""))
    if not check.title:
        check.problems.append("missing 'title': what the rule is, in a few words.")
    check.level = raw.get("level", "error")
    if check.level not in ("error", "warning"):
        check.problems.append(f"'level' is {check.level!r}. It is \"error\" or \"warning\".")
    check.sermons = raw.get("sermons", "public")
    if check.sermons not in ("public", "all"):
        check.problems.append(f"'sermons' is {check.sermons!r}. It is \"public\" (those on the website) or \"all\".")
    check.since = str(raw.get("since", ""))
    if check.since and not contracts._is_date(check.since):
        check.problems.append(f"'since' is {check.since!r}. It is a day, written like 2026-01-31.")
    check.needs = tuple(raw.get("needs", ()))
    check.shape = dict(raw.get("shape", {}))
    for piece in (*check.needs, *check.shape):
        if piece not in contracts.pieces():
            check.problems.append(f"names {piece!r}, which is not a piece of sermon data. `uv run kit pieces` lists them.")
    for piece, schema in check.shape.items():
        try:
            Draft202012Validator.check_schema(schema)
        except Exception as err:
            check.problems.append(f"[shape.{piece}] is not a valid JSON Schema ({err}).")
    code = path.with_suffix(".py")
    check.code = code if code.exists() else None
    if not (check.needs or check.shape or check.code):
        check.problems.append("has no rule: give it 'needs', a [shape.<piece>], or a .py file beside it with a check(record) function.")
    return check


@lru_cache(maxsize=1)
def every() -> dict[str, Check]:
    if not FOLDER.is_dir():
        return {}
    return {CUSTOM_PREFIX + p.stem: _read(p) for p in sorted(FOLDER.glob("*.toml"))}


def _code(check: Check):
    spec = importlib.util.spec_from_file_location("kit_check_" + check.path.stem.replace("-", "_"), check.code)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def run(check: Check, record: dict) -> list[str]:
    """What one check finds wrong with one sermon. Empty when the sermon passes, or when
    the check is not for it."""
    if check.problems:
        return []
    if check.sermons == "public" and not records.is_public(record):
        return []
    if check.since and str(record.get("date", "")) < check.since:
        return []
    found = [f"has no {contracts.pieces()[p].title.lower()}" for p in check.needs if not records.has(record, p)]
    for piece, schema in check.shape.items():
        if piece in record:
            found += [f"{piece}: {contracts._plain(e)}" for e in Draft202012Validator(schema).iter_errors(record[piece])]
    if check.code:
        try:
            more = _code(check).check(record)
        except Exception as err:  # the church's own code failed; say so, and do not hide it
            more = [f"its code failed ({type(err).__name__}: {err})"]
        found += [str(line) for line in (more or [])]
    return found
