"""Begin sermons from a folder of old recordings, reading their details from file names."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from kit import media
from kit.bible import find_refs

_WORDS = ("date", "title", "speaker", "passage")
_ISO = re.compile(r"(?<!\d)(\d{4})[-_.](\d{2})[-_.](\d{2})(?!\d)")
_NO_COLON = re.compile(r"(?<=\d)[_.](?=\d)")  # what stands in for a colon between chapter and verse


_DATE_PARTS = {"Y": r"\d{4}", "y": r"\d{2}", "m": r"\d{1,2}", "d": r"\d{1,2}", "j": r"\d{1,3}",
               "B": r"[A-Za-z]+", "b": r"[A-Za-z]{3,9}\.?"}


def date_regex(date_format: str) -> str:
    """What a date written in this format looks like, so that {date} takes exactly the
    date and no more ("04-21-19" out of "04-21-19 He Is Risen")."""
    out, i = "", 0
    while i < len(date_format):
        char = date_format[i]
        if char == "%" and i + 1 < len(date_format):
            out += _DATE_PARTS.get(date_format[i + 1], r".+?")
            i += 2
        else:
            out += r"\s*" if char == " " else re.escape(char)
            i += 1
    return out


class NamePattern:
    """A name pattern as the ways it may be matched, the strictest first."""

    def __init__(self, *tries: re.Pattern):
        self.tries = tries

    def match(self, text: str) -> re.Match | None:
        for one in self.tries:
            if found := one.match(text):
                return found
        return None


def pattern_regex(pattern: str, date_format: str = "%Y-%m-%d") -> NamePattern:
    """A name pattern such as "{date} - {title}" as something to match names with. The
    date takes what a date in the church's format looks like. Of the other words, the
    last takes whatever is left and the rest take as little as fits.

    A space in the pattern stands for spaces or underscores in the name, so that the
    hyphen in "Spirit-Filled" or "8:28-30" is not taken for the " - " between two words.
    A name that does not fit that way is tried again with the spaces left out
    ("2019-04-21-He Is Risen")."""
    parts = re.split(r"\{(\w+)\}", pattern)
    words = [w for w in parts[1::2]]
    unknown = [w for w in words if w not in _WORDS]
    if unknown:
        raise SystemExit(f"config/import-archive.toml: name_pattern uses {{{unknown[0]}}}. It knows {{date}}, {{title}}, {{speaker}} and {{passage}}.")

    def build(space: str) -> re.Pattern:
        out = ""
        for i, part in enumerate(parts):
            if i % 2 == 0:  # what is written between the words
                out += re.sub(r"(?:\\ )+", lambda _: space, re.escape(part))
            elif part == "date":
                out += f"(?P<date>{date_regex(date_format)})"
            else:
                last = [w for w in words if w != "date"][-1:]
                out += f"(?P<{part}>.+)" if [part] == last else f"(?P<{part}>.+?)"
        return re.compile(rf"^\s*{out}\s*$")

    return NamePattern(build(r"[\s_]+"), build(r"[\s_]*"))


def read_name(stem: str, pattern: NamePattern, date_format: str) -> dict | None:
    """The details in one file's name, or None when it holds no date that can be read."""
    out = {"date": "", "title": "", "speaker": "", "passage": ""}
    fits = pattern.match(stem)
    if fits:
        found = {k: (v or "").strip(" -_") for k, v in fits.groupdict().items()}
        try:
            out["date"] = datetime.strptime(found.get("date", ""), date_format).date().isoformat()
        except ValueError:
            fits = None
        else:
            out.update({k: v for k, v in found.items() if k != "date"})
    if not fits:
        iso = _ISO.search(stem)
        if not iso:
            return None
        try:
            out["date"] = datetime(int(iso[1]), int(iso[2]), int(iso[3])).date().isoformat()
        except ValueError:
            return None
        out["title"] = (stem[: iso.start()] + " " + stem[iso.end() :]).strip(" -_.")
    # A file's name cannot hold a colon, so "Romans 8_28-30" and "Romans 8.28-30" are read
    # as Romans 8:28-30, in the title only where that makes a chapter and verse.
    colon = _NO_COLON.sub(":", out["title"])
    if colon != out["title"] and any(":" in r.label for r in find_refs(re.sub(r"[_\s]+", " ", colon), strict=True)):
        out["title"] = colon
    out["title"] = re.sub(r"[_\s]+", " ", out["title"]).strip()
    out["speaker"] = re.sub(r"[_\s]+", " ", out["speaker"]).strip()
    if out["passage"]:
        out["passage"] = "; ".join(r.label for r in find_refs(re.sub(r"[_\s]+", " ", _NO_COLON.sub(":", out["passage"])), strict=True))
    elif refs := find_refs(out["title"], strict=True):
        out["passage"] = "; ".join(r.label for r in refs)  # a reference written in the title
    return out


def start(job) -> list[dict]:
    settings = job.settings
    folder = Path(str(job.args["folder"])).expanduser().resolve()
    if not folder.is_dir():
        raise SystemExit(f"There is no folder at {folder}.")
    pattern = pattern_regex(settings["name_pattern"], settings["date_format"])
    endings = {e.lower() for e in settings["endings"]}
    known = {(r.get("recording") or {}).get("original") for r in job.records}
    files = sorted(p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in endings)
    found, unread = [], []
    for file in files:
        if file.name in known:
            continue
        details = read_name(file.stem, pattern, settings["date_format"])
        if details is None:
            unread.append(file.name)
            continue
        found.append((details, file))
    found.sort(key=lambda pair: (pair[0]["date"], pair[1].name))
    if job.args.get("limit") is not None:
        found = found[: int(job.args["limit"])]
    out = []
    for details, file in found:
        try:
            info = media.probe(file)
        except media.MediaError as err:
            job.log(str(err))
            continue
        out.append({
            "match": {"original": file.name},
            "pieces": {
                "recording": {"file": str(file), "original": file.name, "kind": info["kind"], "duration": info["duration"]},
                "date": details["date"],
                "title": details["title"],
                "speaker": details["speaker"] or settings["speaker"],
                "passage": details["passage"],
            },
        })
    job.log(f"{len(files)} recordings in {folder}: {len(files) - len(found) - len(unread)} already taken in or held back, {len(out)} new")
    for name in unread[:20]:
        job.log(f"left alone, no date could be read in its name: {name}")
    if len(unread) > 20:
        job.log(f"and {len(unread) - 20} more with no date in their names")
    return out
