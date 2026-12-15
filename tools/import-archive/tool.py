"""Begin sermons from a folder of old recordings, reading their details from file names."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from kit import media
from kit.bible import find_refs

_WORDS = ("date", "title", "speaker", "passage")
_ISO = re.compile(r"(?<!\d)(\d{4})[-_.](\d{2})[-_.](\d{2})(?!\d)")


def pattern_regex(pattern: str) -> re.Pattern:
    """A name pattern such as "{date} - {title}" as a regular expression. The last word
    takes whatever is left; the others take as little as fits."""
    parts = re.split(r"\{(\w+)\}", pattern)
    words = [w for w in parts[1::2]]
    unknown = [w for w in words if w not in _WORDS]
    if unknown:
        raise SystemExit(f"config/import-archive.toml: name_pattern uses {{{unknown[0]}}}. It knows {{date}}, {{title}}, {{speaker}} and {{passage}}.")
    out = ""
    for i, part in enumerate(parts):
        if i % 2 == 0:  # what is written between the words; a space stands for any spaces, or none
            out += re.sub(r"(?:\\ )+", lambda _: r"\s*", re.escape(part))
        else:
            out += f"(?P<{part}>.+)" if part == words[-1] else f"(?P<{part}>.+?)"
    return re.compile(rf"^\s*{out}\s*$")


def read_name(stem: str, pattern: re.Pattern, date_format: str) -> dict | None:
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
    out["title"] = re.sub(r"[_\s]+", " ", out["title"]).strip()
    if out["passage"]:
        out["passage"] = "; ".join(r.label for r in find_refs(out["passage"], strict=True))
    elif refs := find_refs(out["title"], strict=True):
        out["passage"] = "; ".join(r.label for r in refs)  # a reference written in the title
    return out


def start(job) -> list[dict]:
    settings = job.settings
    folder = Path(str(job.args["folder"])).expanduser().resolve()
    if not folder.is_dir():
        raise SystemExit(f"There is no folder at {folder}.")
    pattern = pattern_regex(settings["name_pattern"])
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
