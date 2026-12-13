"""Check the church's settings and data files against the format in docs/data-format.md
(at the top of the repository).

Run it after anything writes to data/ by hand or by an agent, and before a commit:

    uv run python -m sermons.check

A problem that would break the site or lose a sermon is an error, and the command exits
with 1. Anything odd but harmless is a warning. Nothing is changed.

It also reads every text file in agent/ (the agent's notes, tools and logs) for things
that must never be in a public repository: keys, passwords, sign-in codes, email
addresses, phone numbers and links to private files. Each one found is an error. It finds
the obvious ones only, so it does not replace care.
"""

from __future__ import annotations

import json
import re
from datetime import date, datetime
from pathlib import Path

from . import DATA, ROOT, SERMON_DIR, TRANSCRIPT_DIR
from .bible import find_refs
from .config import settings

SUMMARY_DIR = DATA / "summaries"
ID = re.compile(r"\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*")
# Keys every sermon record has, and the type of each.
RECORD = {
    "id": str, "guid": str, "title": str, "date": str, "published": str, "speaker": str,
    "passage": str, "summary": str, "duration": (int, float), "audio_url": str, "link": str,
    "image": str,
}
# Places a sermon can be published to, as named in a record's "published_to".
DESTINATIONS = ("youtube", "spotify", "facebook")

# What must not be written in agent/, which anyone can read once it is pushed. Each is a
# name for the report and a pattern. The report never repeats what was found.
_VALUE = r"(?=\S*\d)\S{6,}"  # six or more characters with a digit among them
PRIVATE = (
    ("a key or token", re.compile(
        r"AIza[0-9A-Za-z_-]{30,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{20,}"
        r"|sk-[A-Za-z0-9_-]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}|ya29\.[\w-]{20,}"
        r"|EAA[A-Za-z0-9]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("what looks like a password, key or sign-in code", re.compile(
        r"(?i)\b(?:password|passcode|passwd|pass phrase|passphrase|pin|otp|secret|token"
        r"|api[ _-]?key|(?:sign[ -]?in|log[ -]?in|verification|security|one[ -]time|2fa) code)\b"
        r"\s*(?:is|was|[:=])\s*[\"'`]?" + _VALUE)),
    ("an email address", re.compile(
        r"(?i)\b(?!no-?reply@)[\w.+-]+@(?!example\.(?:org|com|net)\b)[\w-]+(?:\.[\w-]+)+")),
    ("a phone number", re.compile(
        r"(?<![\w-])(?:\+?1[-. ])?\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?![\w-])|(?<!\w)\+\d[\d ()-]{8,}\d")),
    ("a link to a private file or folder", re.compile(
        r"(?i)https?://(?:(?:drive|docs|sheets|forms|photos)\.google\.com|forms\.gle"
        r"|(?:www\.)?dropbox\.com|1drv\.ms|onedrive\.live\.com|[\w-]+\.sharepoint\.com"
        r"|(?:app\.)?box\.com)/\S+")),
)


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, path: Path, message: str) -> None:
        self.errors.append(f"{_name(path)}: {message}")

    def warn(self, path: Path, message: str) -> None:
        self.warnings.append(f"{_name(path)}: {message}")


def _name(path: Path) -> str:
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def _read(path: Path, report: Report, kind: type = dict):
    """The file's JSON, or None (with an error reported) when it can't be used."""
    try:
        found = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as err:
        report.error(path, f"cannot be read as JSON ({err}).")
        return None
    if not isinstance(found, kind):
        report.error(path, f"should hold {'an object' if kind is dict else 'a list'}.")
        return None
    return found


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def check_record(path: Path, report: Report) -> dict | None:
    record = _read(path, report)
    if record is None:
        return None
    for key, kind in RECORD.items():
        if key not in record:
            report.error(path, f"missing '{key}'.")
        elif not isinstance(record[key], kind) or isinstance(record[key], bool):
            report.error(path, f"'{key}' has the wrong type.")
    if any(key not in record or not isinstance(record[key], kind) for key, kind in RECORD.items()):
        return None
    if record["id"] != path.stem:
        report.error(path, f"'id' is {record['id']!r} but the file is named {path.name}.")
    if not ID.fullmatch(record["id"]):
        report.error(path, "'id' should look like 2026-03-08-the-good-shepherd.")
    try:
        date.fromisoformat(record["date"])
    except ValueError:
        report.error(path, f"'date' {record['date']!r} is not a date like 2026-03-08.")
    else:
        if not record["id"].startswith(record["date"]):
            report.warn(path, "'id' does not start with the sermon's date.")
    try:
        datetime.fromisoformat(record["published"])
    except ValueError:
        report.error(path, f"'published' {record['published']!r} is not a time like 2026-03-08T17:30:00+00:00.")
    if not record["title"].strip():
        report.error(path, "'title' is empty.")
    if record["duration"] < 0:
        report.error(path, "'duration' is negative.")
    if not record["audio_url"] and not record.get("youtube_id"):
        report.error(path, "has neither 'audio_url' nor 'youtube_id', so the page would have nothing to play.")
    if record["passage"] and not find_refs(record["passage"], strict=True):
        report.warn(path, f"'passage' {record['passage']!r} is not read as a Scripture reference.")
    bounds = record.get("sermon")
    if bounds is not None and not _good_bounds(bounds):
        report.error(path, "'sermon' should be {\"start\": seconds, \"end\": seconds} with start before end.")
    if "source_file" in record and not (isinstance(record["source_file"], str) and record["source_file"]):
        report.error(path, "'source_file' should be the original file's name.")
    places = record.get("published_to")
    if places is not None:
        if not isinstance(places, dict) or not all(isinstance(v, str) for v in places.values()):
            report.error(path, "'published_to' should map each place to the link there.")
        else:
            for place, link in places.items():
                if place not in DESTINATIONS:
                    report.warn(path, f"'published_to' names {place!r}. Known: {', '.join(DESTINATIONS)}.")
                if link and not link.startswith("https://"):
                    report.error(path, f"'published_to' {place} link {link!r} is not an https address.")
    return record


def _good_bounds(bounds) -> bool:
    return (
        isinstance(bounds, dict)
        and _is_number(bounds.get("start"))
        and _is_number(bounds.get("end"))
        and 0 <= bounds["start"] < bounds["end"]
    )


def check_transcript(path: Path, report: Report) -> None:
    transcript = _read(path, report)
    if transcript is None:
        return
    if not isinstance(transcript.get("model"), str):
        report.error(path, "missing 'model' (the name of what transcribed it).")
    if not _is_number(transcript.get("duration")):
        report.error(path, "missing 'duration' in seconds.")
    segments = transcript.get("segments")
    if not isinstance(segments, list) or not segments:
        report.error(path, "'segments' should be a list of [start, end, text], and not empty.")
        return
    last = 0.0
    for n, seg in enumerate(segments):
        good = (
            isinstance(seg, list)
            and len(seg) == 3
            and _is_number(seg[0])
            and _is_number(seg[1])
            and isinstance(seg[2], str)
        )
        if not good:
            report.error(path, f"segment {n} should be [start seconds, end seconds, text].")
            return
        if seg[1] < seg[0]:
            report.error(path, f"segment {n} ends before it starts.")
            return
        if seg[0] < last:
            report.warn(path, f"segment {n} starts before the one before it.")
            return
        last = seg[0]


def check_summary(path: Path, known_topics: set[str], report: Report) -> None:
    summary = _read(path, report)
    if summary is None:
        return
    if not isinstance(summary.get("summary"), str) or not summary["summary"].strip():
        report.error(path, "'summary' is missing or empty.")
    if not isinstance(summary.get("model"), str):
        report.warn(path, "missing 'model' (the name of what wrote it).")
    topics = summary.get("topics", [])
    if not isinstance(topics, list) or not all(isinstance(t, str) for t in topics):
        report.error(path, "'topics' should be a list of topic names.")
        topics = []
    for topic in topics:
        if topic not in known_topics:
            report.warn(path, f"topic {topic!r} is not in data/topics.json, so the site leaves it out.")
    sections = summary.get("sections", [])
    if not isinstance(sections, list):
        report.error(path, "'sections' should be a list.")
        sections = []
    for n, sec in enumerate(sections):
        good = (
            isinstance(sec, dict)
            and isinstance(sec.get("topic"), str)
            and _is_number(sec.get("start"))
            and _is_number(sec.get("end"))
            and sec["start"] < sec["end"]
            and isinstance(sec.get("note", ""), str)
        )
        if not good:
            report.error(path, f"section {n} should have a 'topic', and a 'start' before its 'end', in seconds.")
        elif sec["topic"] not in known_topics:
            report.warn(path, f"section topic {sec['topic']!r} is not in data/topics.json, so the site leaves it out.")
    if "title" in summary and not (isinstance(summary["title"], str) and summary["title"].strip()):
        report.error(path, "'title' is empty.")
    if "anchor" in summary and not (isinstance(summary["anchor"], str) and find_refs(summary["anchor"], strict=True)):
        report.error(path, f"'anchor' {summary['anchor']!r} is not read as a Scripture reference.")
    if "topical" in summary and not isinstance(summary["topical"], bool):
        report.error(path, "'topical' should be true or false.")
    if "sermon" in summary and not _good_bounds(summary["sermon"]):
        report.error(path, "'sermon' should be {\"start\": seconds, \"end\": seconds} with start before end.")


def check_topics(path: Path, report: Report) -> set[str]:
    """The topic names, after checking the list's shape."""
    names: set[str] = set()
    if not path.exists():
        report.error(path, "not found. The starter repo ships one; copy it back.")
        return names
    groups = _read(path, report, list)
    for group in groups or []:
        if not isinstance(group, dict) or not isinstance(group.get("group"), str) or not isinstance(group.get("topics"), list):
            report.error(path, "each entry should be {\"group\": name, \"topics\": [...]}.")
            continue
        for topic in group["topics"]:
            if not isinstance(topic, dict) or not isinstance(topic.get("name"), str) or not topic["name"].strip():
                report.error(path, f"a topic in {group['group']!r} has no 'name'.")
                continue
            if topic["name"] in names:
                report.error(path, f"topic {topic['name']!r} is listed twice.")
            names.add(topic["name"])
            if not isinstance(topic.get("synonyms", []), list):
                report.error(path, f"topic {topic['name']!r}: 'synonyms' should be a list.")
    return names


def check_agent_folder(folder: Path, report: Report) -> None:
    """Report anything in the agent's folder that should not be in a public repository."""
    if not folder.is_dir():
        return
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue  # not a text file
        for number, line in enumerate(text.splitlines(), 1):
            for what, pattern in PRIVATE:
                if pattern.search(line):
                    report.error(
                        path,
                        f"line {number} has {what}. This folder is public once pushed. "
                        "Take it out and describe it in words (\"the church mailbox\", "
                        "\"the upload folder\").",
                    )


def check(report: Report | None = None) -> Report:
    report = report or Report()
    settings()  # stops with a plain message if church.toml has a problem
    known_topics = check_topics(DATA / "topics.json", report)

    records: dict[str, dict] = {}
    for path in sorted(SERMON_DIR.glob("*.json")):
        record = check_record(path, report)
        if record:
            records[path.stem] = record
    for key, what in (("guid", "the same 'guid'"), ("source_file", "the same 'source_file'")):
        seen: dict[str, str] = {}
        for sermon_id, record in records.items():
            value = record.get(key)
            if value and value in seen:
                report.error(
                    SERMON_DIR / f"{sermon_id}.json",
                    f"has {what} as {seen[value]}.json, so one sermon is recorded twice.",
                )
            elif value:
                seen[value] = sermon_id

    for path in sorted(TRANSCRIPT_DIR.glob("*.json")):
        if path.stem not in records:
            report.warn(path, "has no sermon record in data/sermons/, so it is not used.")
        check_transcript(path, report)
    for path in sorted(SUMMARY_DIR.glob("*.json")):
        if path.stem not in records:
            report.warn(path, "has no sermon record in data/sermons/, so it is not used.")
        elif not (TRANSCRIPT_DIR / path.name).exists():
            report.warn(path, "has no transcript beside it in data/transcripts/.")
        check_summary(path, known_topics, report)

    overrides_path = DATA / "overrides.json"
    if overrides_path.exists():
        overrides = _read(overrides_path, report)
        for sermon_id, changes in (overrides or {}).items():
            if not isinstance(changes, dict):
                report.error(overrides_path, f"{sermon_id!r} should map to an object of corrections.")
            elif sermon_id not in records:
                report.warn(overrides_path, f"{sermon_id!r} is not a sermon in data/sermons/.")
    check_agent_folder(ROOT / "agent", report)
    return report


def main() -> None:
    report = check()
    for line in report.warnings:
        print(f"warning: {line}")
    for line in report.errors:
        print(f"error: {line}")
    sermons = len(list(SERMON_DIR.glob("*.json")))
    transcripts = len(list(TRANSCRIPT_DIR.glob("*.json")))
    summaries = len(list(SUMMARY_DIR.glob("*.json")))
    print(
        f"checked {sermons} sermons, {transcripts} transcripts, {summaries} summaries: "
        f"{len(report.errors)} errors, {len(report.warnings)} warnings"
    )
    raise SystemExit(1 if report.errors else 0)


if __name__ == "__main__":
    main()
