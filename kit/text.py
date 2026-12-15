"""Small helpers for transcripts and times, shared by tools."""

from __future__ import annotations

import re


def clock(seconds: float) -> str:
    s = int(seconds)
    h, m, s = s // 3600, s % 3600 // 60, s % 60
    return f"{h}:{m:02}:{s:02}" if h else f"{m}:{s:02}"


def seconds(marker: str) -> int | None:
    """A time marker such as [12:34] or 1:02:03 as seconds, or None if it is not one."""
    parts = marker.strip(" []").split(":")
    if not 2 <= len(parts) <= 3 or not all(p.isdigit() for p in parts):
        return None
    total = 0
    for part in parts:
        total = total * 60 + int(part)
    return total


def paragraphs(segments: list[list]) -> list[dict]:
    """Group sentence segments into readable paragraphs: start time + segment indexes."""
    out: list[dict] = []
    current: list[int] = []

    def flush() -> None:
        out.append({"t": int(segments[current[0]][0]), "segs": list(current)})
        current.clear()

    for i, seg in enumerate(segments):
        current.append(i)
        length = sum(len(segments[j][2]) for j in current)
        gap = segments[i + 1][0] - seg[1] if i + 1 < len(segments) else 0
        if length >= 700 or (length >= 250 and gap >= 1.5) or gap >= 6:
            flush()
    if current:
        flush()
    return out


def marked(segments: list[list]) -> str:
    """The transcript as shown to a reader or a model: one paragraph a line, each starting
    with its time marker. These are the same paragraphs the website shows."""
    return "\n".join(
        f"[{clock(p['t'])}] " + " ".join(segments[i][2] for i in p["segs"]) for p in paragraphs(segments)
    )


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60].strip("-") or "sermon"
