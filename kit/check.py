"""Check everything the church keeps: its settings, its sermon data, its tools' settings
and its flows.

Run it after anything changes, and before a commit:

    uv run kit check

A problem that would break the website, lose a sermon or stop a flow is an error, and
the command exits with 1. Anything odd but harmless is a warning. Nothing is changed.

It also holds every sermon to the church's own checks in custom/checks/, and reads every
text file in agent/, config/, custom/, flows/ and resources/ for things that
must never be in a public repository: keys, passwords, sign-in codes, email addresses,
phone numbers and links to private files. Each one found is an error. It finds the
obvious ones only, so it does not replace care.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from . import CONFIG, CUSTOM_PREFIX, DATA, FLOWS, FORMAT, KIT, PICTURE_DIR, RESOURCES, ROOT, SERMON_DIR, TRANSCRIPT_DIR
from . import contracts, flows, products, records, rules, tools
from .settings import settings

# Pieces that sit on the record under their own name, in the shape the contract gives.
ON_RECORD = ("title", "date", "speaker", "passage", "topical", "description", "summary", "topics",
             "sections", "duration", "published", "bounds", "loudness", "places")
# Keys from the earlier data format. A record that still has one has not been migrated.
OLD_KEYS = ("guid", "audio_url", "audio_bytes", "link", "image", "youtube_id", "published_to", "source_file", "sermon")

# What must not be written where anyone can read it once it is pushed. Each is a name for
# the report and a pattern. The report never repeats what was found.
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
# Folders a church or its agent writes in, which are public once pushed.
PUBLIC_FOLDERS = ("agent", "config", "custom", "flows", "resources")

# The tools that come with the kit. Anything else in tools/ is a church's own from before
# custom/ existed, and `uv run kit migrate` moves it there. tests/test_contracts.py holds
# this list to the folder.
KIT_TOOLS = (
    "cut-recording", "fetch-recording", "grab-frame", "hide-stream", "import-archive", "import-podcast",
    "import-youtube", "level-audio", "make-subtitles", "make-video", "post-facebook", "post-podcast",
    "post-youtube", "push-to-github", "read-picture", "read-transcript", "slide-designed", "slide-plain",
    "take-in", "transcribe", "write-posts",
)


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, path: Path | str, message: str) -> None:
        self.errors.append(f"{_name(path)}: {message}")

    def warn(self, path: Path | str, message: str) -> None:
        self.warnings.append(f"{_name(path)}: {message}")


def _name(path: Path | str) -> str:
    if isinstance(path, str):
        return path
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


def check_record(path: Path, known_topics: set[str], known_flows: dict, report: Report) -> dict | None:
    record = _read(path, report)
    if record is None:
        return None
    old = [key for key in OLD_KEYS if key in record]
    if old:
        report.error(path, f"is in the earlier data format (it has '{old[0]}'). Run `uv run kit migrate`.")
        return None
    if record.get("id") != path.stem:
        report.error(path, f"'id' is {record.get('id')!r} but the file is named {path.name}.")
        return None
    if not records.ID.fullmatch(record["id"]):
        report.error(path, "'id' should look like 2026-03-08-the-good-shepherd.")
    custom = [key for key in record if key.startswith(CUSTOM_PREFIX)]
    for piece in (*ON_RECORD, *custom):
        if piece not in record:
            continue
        if piece not in contracts.pieces():
            report.warn(path, f"has '{piece}', but {contracts.where(piece, 'pieces')} is not there to say what it is.")
            continue
        for problem in contracts.validate(piece, record[piece]):
            # A passage the kit cannot read still shows on the page; it just is not linked.
            (report.warn if "Scripture reference" in problem else report.error)(path, problem)
    if isinstance(record.get("date"), str) and not record["id"].startswith(record["date"]):
        report.warn(path, "'id' does not start with the sermon's date.")
    for topic in record.get("topics") or []:
        if isinstance(topic, str) and topic not in known_topics:
            report.warn(path, f"topic {topic!r} is not in data/topics.json, so the site leaves it out.")
    for section in record.get("sections") or []:
        if isinstance(section, dict) and section.get("topic") not in known_topics:
            report.warn(path, f"section topic {section.get('topic')!r} is not in data/topics.json, so the site leaves it out.")

    pointer = record.get("transcript")
    if pointer is not None:
        if not isinstance(pointer, dict) or not isinstance(pointer.get("file"), str):
            report.error(path, "'transcript' should point to its file: {\"file\": \"transcripts/<id>.json\", ...}.")
        elif not (DATA / pointer["file"]).exists():
            report.error(path, f"'transcript' points to {pointer['file']}, which is not in data/.")
    picture = record.get("picture")
    if picture is not None:
        if not isinstance(picture, dict) or contracts.validate("picture", picture):
            report.error(path, "'picture' should hold either \"file\" (in data/pictures/) or \"url\" (an https address).")
        elif picture.get("file") and not (DATA / picture["file"]).exists():
            report.error(path, f"'picture' points to {picture['file']}, which is not in data/.")
    held = record.get("recording")
    if held is not None:
        if not isinstance(held, dict) or not held.get("file") or held.get("kind") not in ("audio", "video"):
            report.error(path, "'recording' should hold the file's name and whether it is \"audio\" or \"video\".")
    if "hidden" in record and not isinstance(record["hidden"], bool):
        report.error(path, "'hidden' should be true or false.")

    flow = record.get("flow")
    if flow is not None:
        if not isinstance(flow, dict) or not isinstance(flow.get("name"), str) or not isinstance(flow.get("steps", {}), dict):
            report.error(path, "'flow' should hold the flow's name and the steps done.")
        elif flow["name"] not in known_flows:
            if not flow.get("finished"):  # a sermon that finished a flow since removed has nothing left to do
                report.warn(path, f"is on the flow {flow['name']!r}, which is not in flows/.")
        else:
            for step in flow.get("steps", {}):
                if step not in known_flows[flow["name"]].steps:
                    report.warn(path, f"notes a step '{step}' that the flow {flow['name']!r} no longer has.")
    filled = record.get("filled", {})
    if not isinstance(filled, dict):
        report.error(path, "'filled' should map each piece to what filled it.")
    else:
        for key, entry in filled.items():
            base = key.partition(".")[0]
            if base not in contracts.pieces():
                report.warn(path, f"'filled' names {key!r}, which is not a piece of sermon data.")
            if not isinstance(entry, dict) or entry.get("by") not in ("person", "tool", "agent"):
                report.error(path, f"'filled' entry {key!r} should say who filled it: \"person\", \"tool\" or \"agent\".")
    for key in record:
        if key not in records.KEYS and not key.startswith(CUSTOM_PREFIX):
            report.warn(path, f"has a key '{key}' that the kit does not know.")
    return record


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


def check_private(folder: Path, report: Report) -> None:
    """Report anything in a folder that should not be in a public repository."""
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


# What was once a folder in tools/ and is the kit's still, somewhere else. A machine that
# worked in the earlier layout can have files git ignores left behind there (a .venv, a
# cache); they are not a tool of the church's own.
WAS_A_TOOL = ("sermon-index",)


def check_tools(report: Report) -> None:
    for tool in tools.every().values():
        for problem in tool.problems:
            report.error(f"{tool.where}/tool.toml", problem)
    for product in products.every().values():
        for problem in product.problems:
            report.error(f"{product.where}/product.toml", problem)
    known = {**tools.every(), **products.every()}
    if (ROOT / "tools").is_dir():
        for folder in sorted(p for p in (ROOT / "tools").iterdir() if p.is_dir() and p.name not in KIT_TOOLS and p.name not in WAS_A_TOOL and p.name != "__pycache__"):
            if all("__pycache__" in f.parts for f in folder.rglob("*") if f.is_file()):
                continue  # what is left of a folder that has moved
            report.error(f"tools/{folder.name}", "did not come with the kit. What a church makes for itself lives in custom/tools/, "
                         f"and is called {CUSTOM_PREFIX}{folder.name}. Run `uv run kit migrate` to move it.")
    if CONFIG.is_dir():
        for path in sorted(CONFIG.glob("*.toml")):
            tool = known.get(path.stem)
            if tool is None:
                hint = (f" A tool of the church's own is called {CUSTOM_PREFIX}{path.stem}, so its settings are in "
                        f"config/{CUSTOM_PREFIX}{path.stem}.toml." if (CUSTOM_PREFIX + path.stem) in known else "")
                report.error(path, f"is named for {path.stem!r}, which is not a tool or a product. `uv run kit tools` lists the tools.{hint}")
                continue
            for problem in tools.settings_problems(tool, tools.config(tool.name), _name(path)):
                report.errors.append(problem)
        for path in sorted(p for p in CONFIG.iterdir() if p.is_file() and p.suffix != ".toml" and p.name != "README.md"):
            if path.name.endswith(".prompt.md"):
                tool = tools.every().get(path.name[: -len(".prompt.md")])
                if tool is None or tool.kind != "agent":
                    report.error(path, "is a prompt for a tool that is not there, or that no agent does. A prompt of the "
                                 "church's own is config/<tool>.prompt.md, for a tool an agent does.")
                continue
            report.warn(path, "is not a settings file (config/<tool>.toml) or a prompt (config/<tool>.prompt.md), so nothing reads it.")
    if RESOURCES.is_dir():
        for folder in sorted(p for p in RESOURCES.iterdir() if p.is_dir()):
            if folder.name not in known:
                report.warn(folder, f"is named for {folder.name!r}, which is not a tool or a product.")


def check_rules(found: dict[str, dict], report: Report) -> None:
    """Hold every sermon to the church's own checks."""
    for rule in rules.every().values():
        for problem in rule.problems:
            report.error(rule.where, problem)
        say = report.error if rule.level == "error" else report.warn
        for sermon_id, record in found.items():
            for line in rules.run(rule, record):
                say(SERMON_DIR / f"{sermon_id}.json", f"{line} ({rule.name}: {rule.title})")


def check_flows(report: Report) -> dict:
    found = flows.every()
    for flow in [*found.values(), *flows.every(FLOWS / "examples").values()]:
        for problem in flows.problems(flow):
            report.error(flow.path, problem)
    for flow in found.values():
        for line in flows.unready(flow):
            report.warn(flow.path, line)
    for path in flows.stale():
        # A warning, not an error: an update to the kit can change a tool's description,
        # and that must not stop a church's website from being built.
        report.warn(path, "no longer matches its flow or the tools it names. Run `uv run kit flows write`.")
    return found


def check(report: Report | None = None) -> Report:
    report = report or Report()
    settings()  # stops with a plain message if church.toml has a problem
    for problem in contracts.problems():
        report.errors.append(problem)

    marker = records.data_format()
    has_data = any(SERMON_DIR.glob("*.json"))
    if (DATA / "summaries").is_dir() or (DATA / "overrides.json").exists() or (marker is None and has_data):
        report.error(DATA, "is in the earlier data format. Run `uv run kit migrate`.")
        return report
    if marker is not None and marker != FORMAT:
        report.error(records.MARKER, f"says format {marker}; this version of the kit reads format {FORMAT}.")
        return report

    known_topics = check_topics(DATA / "topics.json", report)
    check_tools(report)
    known_flows = check_flows(report)

    found: dict[str, dict] = {}
    for path in sorted(SERMON_DIR.glob("*.json")):
        record = check_record(path, known_topics, known_flows, report)
        if record:
            found[path.stem] = record
    seen: dict[tuple, str] = {}
    for sermon_id, record in found.items():
        keys = [("recording", (record.get("recording") or {}).get("original"))]
        keys += [(f"place {place}", entry.get("id")) for place, entry in (record.get("places") or {}).items()
                 if isinstance(entry, dict)]
        for key in keys:
            if not key[1]:
                continue
            if key in seen:
                what = "the same original recording" if key[0] == "recording" else f"the same id in {key[0]}"
                report.error(SERMON_DIR / f"{sermon_id}.json", f"has {what} as {seen[key]}.json, so one sermon is recorded twice.")
            else:
                seen[key] = sermon_id

    check_rules(found, report)

    pointed = {(r.get("transcript") or {}).get("file") for r in found.values() if isinstance(r.get("transcript"), dict)}
    for path in sorted(TRANSCRIPT_DIR.glob("*.json")):
        if f"transcripts/{path.name}" not in pointed:
            report.warn(path, "no sermon's record points to it, so it is not used.")
        check_transcript(path, report)
    pictured = {(r.get("picture") or {}).get("file") for r in found.values() if isinstance(r.get("picture"), dict)}
    if PICTURE_DIR.is_dir():
        for path in sorted(p for p in PICTURE_DIR.iterdir() if p.is_file()):
            if f"pictures/{path.name}" not in pictured:
                report.warn(path, "no sermon's record points to it, so it is not used.")
            if path.stat().st_size > records.PICTURE_BYTES:
                report.error(path, f"is larger than {records.PICTURE_BYTES // 1000} KB. A sermon's picture is kept as a compressed copy.")
    for name in PUBLIC_FOLDERS:
        check_private(ROOT / name, report)
    return report


def main() -> int:
    report = check()
    for line in report.warnings:
        print(f"warning: {line}")
    for line in report.errors:
        print(f"error: {line}")
    sermons = [json.loads(p.read_text(encoding="utf-8")) for p in SERMON_DIR.glob("*.json")] if not report.errors else []
    counted = len(list(SERMON_DIR.glob("*.json")))
    public = sum(records.is_public(s) for s in sermons) if sermons else None
    shown = f" ({public} on the website)" if public is not None else ""
    print(
        f"checked {counted} sermons{shown}, {len(list(TRANSCRIPT_DIR.glob('*.json')))} transcripts, "
        f"{len(flows.every())} flows, {len(tools.every())} tools"
        + (f", {len(rules.every())} checks of its own" if rules.every() else "") + ": "
        f"{len(report.errors)} errors, {len(report.warnings)} warnings"
    )
    return 1 if report.errors else 0
