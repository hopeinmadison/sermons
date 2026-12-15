"""Reading a sermon's details out of the words a church posted with it."""

from __future__ import annotations

import html
import re
from datetime import date

from .bible import find_refs

_SEPARATORS = re.compile(r"\s*(?:\s[-–—]\s|\|)\s*")


def _lines(description: str) -> list[str]:
    text = re.sub(r"</p\s*>|<br\s*/?>", "\n", description or "", flags=re.I)
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    return [ln.strip() for ln in text.splitlines() if ln.strip()]


def parse_description(description: str) -> dict:
    """Split a description like 'John Smith - Matthew 12:15-21' (and whatever follows it)
    into {"speaker", "passage", "description"}."""
    lines = _lines(description)
    header: list[str] = []
    while lines and len(header) < 2 and len(lines[0]) <= 80:
        header.append(lines.pop(0))
    head = " | ".join(header)
    refs = find_refs(head, strict=True)

    rest = head
    for ref in reversed(refs):
        rest = rest[: ref.start] + " | " + rest[ref.end :]
    speaker = ""
    for piece in _SEPARATORS.split(rest):
        piece = re.sub(r"^Pastor\s+", "", piece.strip(" -–—|:,"))
        if piece and len(piece.split()) <= 4 and piece[0].isupper() and not speaker:
            if not re.match(r"(?i)a look at", piece):
                speaker = piece
    return {
        "speaker": speaker,
        "passage": "; ".join(r.label for r in refs),
        "description": " ".join(lines),
    }


def since_day(value: str, where: str) -> str:
    """A tool's 'since' setting as a day written year first, or "" when it is not set."""
    value = (value or "").strip()
    if not value:
        return ""
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        raise SystemExit(f"{where}: 'since' is {value!r}. Write a day like 2026-12-01, or leave it empty.") from None


def https(url: str) -> str:
    """An address as https, since a page served over https cannot play or link plain http."""
    url = (url or "").strip()
    return "https://" + url[7:] if url.startswith("http://") else url
