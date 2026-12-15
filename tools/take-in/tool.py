"""Begin a sermon from a recording someone hands over."""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from kit import media

_ISO = re.compile(r"(?<!\d)(\d{4})[-_.]?(\d{2})[-_.]?(\d{2})(?!\d)")


def date_in(name: str) -> str:
    """A date written in a file's name as year, month, day (2026-03-08 or 20260308), or ""."""
    for year, month, day in _ISO.findall(name):
        try:
            found = date(int(year), int(month), int(day))
        except ValueError:
            continue
        if 1990 <= found.year <= 2100:
            return found.isoformat()
    return ""


def start(job) -> list[dict]:
    args = job.args
    file = Path(str(args["file"])).expanduser().resolve()
    if not file.is_file():
        raise SystemExit(f"There is no file at {file}.")
    info = media.probe(file)
    day = str(args.get("date") or "") or date_in(file.name)
    if not day and job.settings["date_when_missing"] != "ask":
        today = datetime.now(ZoneInfo(job.church["church"]["timezone"])).date()
        if job.settings["date_when_missing"] == "last-sunday":
            today -= timedelta(days=(today.weekday() + 1) % 7)
        day = today.isoformat()
    pieces = {
        "recording": {"file": str(file), "original": file.name, "kind": info["kind"], "duration": info["duration"]},
        "date": day,
        "title": str(args.get("title") or "").strip(),
        "speaker": str(args.get("speaker") or "").strip(),
        "passage": str(args.get("passage") or "").strip(),
    }
    return [{"pieces": pieces, "match": {"original": file.name}}]
