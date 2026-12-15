"""The contracts: every piece of sermon data and every task, read from contracts/.

A piece has one fixed shape. A task says which pieces it needs, which it may use when
they are there, which it always gives, which it gives when they are there to be found,
and which it takes and hands back changed. Tools fulfil
tasks; flows put tools in order. Nothing here knows about any particular tool.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date, datetime
from functools import lru_cache

from jsonschema import Draft202012Validator, FormatChecker

from . import CONTRACTS
from .bible import find_refs


@dataclass(frozen=True)
class Piece:
    name: str
    title: str
    about: str
    kept: str  # "record", "file", "work" or "derived"
    on_record: str
    schema: dict = field(hash=False, compare=False)


@dataclass(frozen=True)
class Task:
    name: str
    title: str
    about: str
    scope: str  # "sermon", "start" (begins sermons) or "collection" (works on all of them)
    needs: tuple[str, ...]
    uses: tuple[str, ...]
    gives: tuple[str, ...]  # what it always hands back when the work is done
    may_give: tuple[str, ...]  # what it hands back when it is there to be found
    changes: tuple[str, ...]

    @property
    def can_give(self) -> tuple[str, ...]:
        return (*self.gives, *self.may_give)


_formats = FormatChecker()


@_formats.checks("date")
def _is_date(value) -> bool:
    if not isinstance(value, str):
        return True
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return len(value) == 10


@_formats.checks("date-time")
def _is_time(value) -> bool:
    if not isinstance(value, str):
        return True
    try:
        datetime.fromisoformat(value)
    except ValueError:
        return False
    return "T" in value


@_formats.checks("scripture")
def _is_scripture(value) -> bool:
    return not isinstance(value, str) or bool(find_refs(value, strict=True))


def _read(folder: str) -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((CONTRACTS / folder).glob("*.json"))]


@lru_cache(maxsize=1)
def pieces() -> dict[str, Piece]:
    return {p["name"]: Piece(**p) for p in _read("pieces")}


@lru_cache(maxsize=1)
def tasks() -> dict[str, Task]:
    out = {}
    for t in _read("tasks"):
        for key in ("needs", "uses", "gives", "may_give", "changes"):
            t[key] = tuple(t.get(key, ()))
        out[t["name"]] = Task(**t)
    return out


def problems() -> list[str]:
    """Anything wrong with the contract files themselves."""
    found = []
    known = pieces()
    for piece in known.values():
        try:
            Draft202012Validator.check_schema(piece.schema)
        except Exception as err:  # jsonschema.SchemaError
            found.append(f"contracts/pieces/{piece.name}.json: its schema is not valid ({err}).")
        if piece.kept not in ("record", "file", "work", "derived"):
            found.append(f"contracts/pieces/{piece.name}.json: 'kept' is {piece.kept!r}.")
    for task in tasks().values():
        for group in (task.needs, task.uses, task.can_give, task.changes):
            for name in group:
                if name not in known:
                    found.append(f"contracts/tasks/{task.name}.json: names a piece {name!r} that is not in contracts/pieces/.")
        if task.scope not in ("sermon", "start", "collection"):
            found.append(f"contracts/tasks/{task.name}.json: 'scope' is {task.scope!r}.")
    return found


_TYPES = {"string": "text", "number": "a number", "integer": "a whole number", "boolean": "true or false",
          "array": "a list", "object": "a group of named values", "null": "empty"}


def _plain(err) -> str:
    """What a schema found wrong, in words a person can act on."""
    kind, want, got = err.validator, err.validator_value, err.instance
    if kind == "type":
        wanted = want if isinstance(want, list) else [want]
        return f"{got!r} should be " + " or ".join(_TYPES.get(w, w) for w in wanted)
    if (kind in ("minLength", "minProperties", "minItems") and want == 1) or (kind == "pattern" and want == r"\S"):
        return "is empty"
    if kind == "maxLength":
        return f"is longer than {want} characters"
    if kind == "pattern" and want.startswith("^https://"):
        return f"{got!r} is not an https address"
    if kind == "minimum":
        return f"{got!r} should be {want} or more"
    if kind == "enum":
        return f"{got!r} should be one of: {', '.join(map(str, want))}"
    if kind == "required":
        missing = [name for name in want if name not in got]
        return "is missing " + ", ".join(f"'{name}'" for name in missing)
    if kind == "additionalProperties" and want is False:
        extra = [name for name in got if name not in err.schema.get("properties", {})]
        return "has what the kit does not know: " + ", ".join(f"'{name}'" for name in extra)
    return err.message


def validate(piece: str, value) -> list[str]:
    """What is wrong with a value offered for a piece, in plain words. Empty when it fits."""
    known = pieces().get(piece)
    if known is None:
        return [f"{piece!r} is not a piece of sermon data."]
    validator = Draft202012Validator(known.schema, format_checker=_formats)
    out = []
    for err in sorted(validator.iter_errors(value), key=lambda e: list(e.absolute_path)):
        where = "".join(f"[{p!r}]" for p in err.absolute_path)
        if err.validator == "format" and err.validator_value == "scripture":
            out.append(f"{piece}{where}: {value!r} is not read as a Scripture reference.")
        elif err.validator == "format":
            out.append(f"{piece}{where}: {err.instance!r} is not a {err.validator_value}.")
        else:
            line = f"{piece}{where}: {_plain(err)}."
            if line not in out:
                out.append(line)
    if piece == "bounds" and not out and not value["start"] < value["end"]:
        out.append("bounds: 'start' must come before 'end'.")
    if piece == "sections" and not out:
        out += [f"sections[{n}]: 'start' must come before 'end'." for n, s in enumerate(value) if not s["start"] < s["end"]]
    return out


def task_schema(task: Task, which: str) -> dict:
    """The JSON Schema of a task's input ("input") or output ("output"). The input holds
    the pieces the task needs and may use. The output holds the pieces it gives, may
    give and changes; a piece that could not be found is null."""
    known = pieces()
    if which == "input":
        required, optional = task.needs, task.uses
        props = {name: known[name].schema for name in (*required, *optional)}
    else:
        required, optional = (), (*task.can_give, *task.changes)
        props = {name: {"anyOf": [known[name].schema, {"type": "null"}]} for name in optional}
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": f"{task.title}: {which}",
        "type": "object",
        "properties": props,
        "required": list(required),
        "additionalProperties": False,
    }


def givers(piece: str) -> list[Task]:
    """The tasks that can give a piece."""
    return [t for t in tasks().values() if piece in t.can_give or piece in t.changes]
