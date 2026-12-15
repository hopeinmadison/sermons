"""Write a subtitle file from a transcript."""

from __future__ import annotations

import textwrap


def captions(segments: list[list], line_length: int = 42, lines: int = 2) -> list[tuple[float, float, str]]:
    """Each sentence as one or more captions of at most `lines` lines. A sentence's time
    is shared out between its captions by how much of its text each holds."""
    out = []
    for start, end, text in segments:
        rows = textwrap.wrap(" ".join(text.split()), line_length) or [""]
        groups = ["\n".join(rows[i : i + lines]) for i in range(0, len(rows), lines)]
        total = sum(len(g) for g in groups) or 1
        at = start
        for group in groups:
            until = at + (end - start) * len(group) / total
            out.append((at, until, group))
            at = until
    return [c for c in out if c[2].strip()]


def stamp(seconds: float, comma: bool) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02}{',' if comma else '.'}{ms:03}"


def written(segments: list[list], kind: str = "srt", line_length: int = 42, lines: int = 2) -> str:
    found = captions(segments, line_length, lines)
    if kind == "vtt":
        body = "\n\n".join(f"{stamp(a, False)} --> {stamp(b, False)}\n{text}" for a, b, text in found)
        return f"WEBVTT\n\n{body}\n"
    return "\n\n".join(f"{n}\n{stamp(a, True)} --> {stamp(b, True)}\n{text}" for n, (a, b, text) in enumerate(found, 1)) + "\n"


def run(job) -> dict:
    kind = job.settings["format"]
    target = job.work / f"subtitles.{kind}"
    text = written(job.needs["transcript"]["segments"], kind, int(job.settings["line_length"]), int(job.settings["lines"]))
    target.write_text(text, encoding="utf-8", newline="\n")
    return {"subtitles": {"file": str(target)}}
