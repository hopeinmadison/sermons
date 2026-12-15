"""The sermon record: reading it, writing it, and the rules for filling it.

A record (data/sermons/<id>.json) holds everything about one sermon, or points to the
file that does: the transcript in data/transcripts/, the picture in data/pictures/, the
recording in work/<id>/ on the machine that holds it.

Every piece records what filled it, under `filled`. A piece with no entry there is a
person's word. No tool replaces a person's word.
"""

from __future__ import annotations

import json
import os
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

from . import DATA, FORMAT, PICTURE_DIR, SERMON_DIR, TRANSCRIPT_DIR, WORK
from .text import slugify

ID = re.compile(r"\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*")
MARKER = DATA / "kit.json"

# The order keys are written in, so every record reads the same way.
KEYS = (
    "id", "title", "date", "speaker", "passage", "topical", "description", "summary",
    "topics", "sections", "duration", "published", "bounds", "recording", "video", "loudness",
    "transcript", "picture", "subtitles", "places", "hidden", "note", "flow", "filled",
)
PLACE_KEYS = ("id", "url", "audio", "bytes", "offset", "at", "hidden", "title", "words")

# A sermon's picture is kept as a compressed copy no larger than this.
PICTURE_BYTES = 400_000
PICTURE_SIZE = (1920, 1080)

_YOUTUBE = re.compile(r"^https://(?:www\.|m\.)?(?:youtube\.com/|youtu\.be/)")


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    tmp.replace(path)


def data_format() -> int | None:
    """The format the data folder is in, or None when there is no marker (version 1 had
    none)."""
    if not MARKER.exists():
        return None
    return json.loads(MARKER.read_text(encoding="utf-8")).get("format")


def mark_format() -> None:
    write_json(MARKER, {"format": FORMAT})


# Reading and writing -----------------------------------------------------------------


def path_for(sermon_id: str) -> Path:
    return SERMON_DIR / f"{sermon_id}.json"


def read(sermon_id: str) -> dict:
    path = path_for(sermon_id)
    if not path.exists():
        raise SystemExit(f"There is no sermon with the id {sermon_id!r} in data/sermons/.")
    return json.loads(path.read_text(encoding="utf-8"))


def every(include_hidden: bool = True) -> list[dict]:
    """Every sermon record, oldest id first."""
    sermons = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(SERMON_DIR.glob("*.json"))]
    return [s for s in sermons if include_hidden or not s.get("hidden")]


def ordered(record: dict) -> dict:
    out = {key: record[key] for key in KEYS if key in record}
    out.update({key: value for key, value in record.items() if key not in out})
    if "places" in out:
        out["places"] = {
            place: {**{k: entry[k] for k in PLACE_KEYS if k in entry},
                    **{k: v for k, v in entry.items() if k not in PLACE_KEYS}}
            for place, entry in out["places"].items()
        }
    return out


def record_text(record: dict) -> str:
    """A record as it is written to its file. The sermon's own details are spread out
    one to a line. The bookkeeping (each section, each step done, what filled each
    piece) is kept to one line an entry, so the file stays short enough to read."""
    dump = lambda value: json.dumps(value, ensure_ascii=False)

    def rows(table: dict, indent: str) -> str:
        return "{\n" + ",\n".join(f"{indent} {dump(k)}: {dump(v)}" for k, v in table.items()) + f"\n{indent}}}"

    parts = []
    for key, value in ordered(record).items():
        if key == "filled" and isinstance(value, dict) and value:
            text = rows(value, " ")
        elif key == "flow" and isinstance(value, dict) and isinstance(value.get("steps"), dict) and value["steps"]:
            inner = [f"  {dump(k)}: {rows(v, '  ') if k == 'steps' else dump(v)}" for k, v in value.items()]
            text = "{\n" + ",\n".join(inner) + "\n }"
        elif key == "sections" and isinstance(value, list) and value:
            text = "[\n" + ",\n".join(f"  {dump(v)}" for v in value) + "\n ]"
        else:
            text = json.dumps(value, ensure_ascii=False, indent=1).replace("\n", "\n ")
        parts.append(f" {dump(key)}: {text}")
    return "{\n" + ",\n".join(parts) + "\n}\n"


def save(record: dict) -> None:
    path = path_for(record["id"])
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(record_text(record), encoding="utf-8", newline="\n")
    tmp.replace(path)


def new_id(day: str, title: str, used: set[str]) -> str:
    base = f"{day}-{slugify(title)}"
    candidate, n = base, 2
    while candidate in used:
        candidate, n = f"{base}-{n}", n + 1
    return candidate


def rename(record: dict, new: str) -> None:
    """Give a sermon a new id, moving every file that is named after it. Only for a
    sermon that is not public yet: its page's address comes from the id."""
    old = record["id"]
    if old == new:
        return
    for folder, suffix in ((TRANSCRIPT_DIR, ".json"), (PICTURE_DIR, ".jpg")):
        if (folder / f"{old}{suffix}").exists():
            (folder / f"{old}{suffix}").replace(folder / f"{new}{suffix}")
    if (WORK / old).is_dir() and not (WORK / new).exists():
        (WORK / old).rename(WORK / new)
    for key, folder in (("transcript", "transcripts"), ("picture", "pictures")):
        pointer = record.get(key)
        if isinstance(pointer, dict) and pointer.get("file", "").startswith(f"{folder}/{old}."):
            pointer["file"] = pointer["file"].replace(f"{folder}/{old}.", f"{folder}/{new}.", 1)
    record["id"] = new
    path_for(old).unlink(missing_ok=True)
    save(record)


# Transcripts -------------------------------------------------------------------------


def transcript_text(transcript: dict) -> str:
    """A transcript as it is written to its file: one sentence on each line, so a person
    can read it and a change to one sentence shows as one changed line."""
    dump = lambda value: json.dumps(value, ensure_ascii=False)
    lines = [
        "{",
        f' "model": {dump(transcript["model"])},',
        f' "duration": {dump(transcript["duration"])},',
        ' "segments": [',
        ",\n".join(f"  [{dump(s[0])}, {dump(s[1])}, {dump(s[2])}]" for s in transcript["segments"]),
        " ]",
        "}",
    ]
    return "\n".join(lines) + "\n"


def write_transcript(sermon_id: str, transcript: dict) -> Path:
    path = TRANSCRIPT_DIR / f"{sermon_id}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(transcript_text(transcript), encoding="utf-8", newline="\n")
    tmp.replace(path)
    return path


def read_transcript(record: dict) -> dict | None:
    pointer = record.get("transcript")
    if not isinstance(pointer, dict) or not pointer.get("file"):
        return None
    path = DATA / pointer["file"]
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


# What a record has -------------------------------------------------------------------


def is_youtube(place: str, entry: dict) -> bool:
    return bool(entry.get("id")) and (place == "youtube" or bool(_YOUTUBE.match(entry.get("url", ""))))


def playable(record: dict) -> list[dict]:
    """Every way the sermon can be played, in the order its places are written: each is
    {"kind": "audio" | "youtube", "place", "offset", "url", and "id" for YouTube}."""
    out = []
    for place, entry in (record.get("places") or {}).items():
        if entry.get("hidden"):
            continue
        offset = entry.get("offset", 0)
        if is_youtube(place, entry):
            url = entry.get("url") or f"https://www.youtube.com/watch?v={entry['id']}"
            out.append({"kind": "youtube", "place": place, "id": entry["id"], "url": url, "offset": offset})
        if entry.get("audio"):
            out.append({"kind": "audio", "place": place, "url": entry["audio"], "offset": offset})
    return out


def is_public(record: dict) -> bool:
    """A sermon is on the website once it has a title, a date and somewhere to play."""
    return bool(record.get("title") and record.get("date") and playable(record)) and not record.get("hidden")


def recording_path(record: dict) -> Path | None:
    """Where the sermon's recording is on this machine, or None when it is not held here."""
    held = record.get("recording")
    if not isinstance(held, dict) or not held.get("file"):
        return None
    path = WORK / record["id"] / held["file"]
    return path if path.exists() else None


def has(record: dict, piece: str, settings: dict | None = None) -> bool:
    """Whether the sermon has a piece. For `places` and `wording` the tool's own settings
    say which place is meant (`place`, or a list in `places`)."""
    settings = settings or {}
    places = record.get("places") or {}
    if piece == "plays_at":
        return bool(playable(record))
    if piece == "recording":
        return recording_path(record) is not None
    if piece == "places":
        wanted = [settings["place"]] if settings.get("place") else list(places)
        return bool(wanted) and all(
            any(places.get(p, {}).get(k) for k in ("id", "url", "audio")) for p in wanted
        )
    if piece == "wording":
        wanted = settings.get("places") or ([settings["place"]] if settings.get("place") else list(places))
        return bool(wanted) and all(places.get(p, {}).get("words") for p in wanted)
    if piece == "transcript":
        pointer = record.get("transcript")
        return isinstance(pointer, dict) and (DATA / pointer.get("file", "-")).exists()
    if piece in ("subtitles", "video"):
        pointer = record.get(piece)
        return isinstance(pointer, dict) and (WORK / record["id"] / pointer.get("file", "-")).exists()
    if piece == "topical":
        return "topical" in record
    value = record.get(piece)
    return value is not None and value != "" and value != [] and value != {}


def get(record: dict, piece: str, settings: dict | None = None):
    """A piece as a task receives it: the transcript's sentences, the recording's full
    path, and so on. None when the sermon does not have it. A tool's settings say which
    place it works on, as for `has`: a tool that posts to one place needs the wording
    for that place, and is given that wording only."""
    if not has(record, piece, settings) and piece != "topical":
        return None
    if piece == "plays_at":
        return playable(record)[0]
    if piece == "transcript":
        return read_transcript(record)
    if piece == "recording":
        return {**record["recording"], "file": str(recording_path(record))}
    if piece == "picture":
        picture = record["picture"]
        return {"file": str(DATA / picture["file"])} if picture.get("file") else dict(picture)
    if piece in ("subtitles", "video"):
        return {"file": str(WORK / record["id"] / record[piece]["file"])}
    if piece == "wording":
        only = (settings or {}).get("place")
        return {
            place: {"title": entry.get("title", ""), "words": entry["words"]}
            for place, entry in record["places"].items()
            if entry.get("words") and only in (None, "", place)
        }
    return record.get(piece)


def filled_by(record: dict, piece: str) -> str:
    """Who gave a piece: "person", "tool" or "agent". With no note of it, a person did."""
    return (record.get("filled") or {}).get(piece, {}).get("by", "person")


# Filling a record --------------------------------------------------------------------


def _note(record: dict, key: str, by: str, tool: str, model: str, at: str, was=None) -> None:
    filled = record.setdefault("filled", {})
    if by == "person" and not tool:
        filled.pop(key, None)  # the default: no note means a person
        return
    entry = {"by": by, "tool": tool, "at": at}
    if model:
        entry["model"] = model
    if isinstance(was, (str, int, float, bool)) and was != "" and len(str(was)) <= 300:
        entry["was"] = was
    filled[key] = entry


def _stands(record: dict, key: str, present: bool, by: str) -> bool:
    """True when a person's word is already there and something else is offering to
    replace it."""
    return present and by != "person" and filled_by(record, key) == "person"


def store_picture(sermon_id: str, source: Path) -> dict:
    """Keep a compressed copy of a picture with the sermon and return the pointer to it."""
    from PIL import Image

    PICTURE_DIR.mkdir(parents=True, exist_ok=True)
    target = PICTURE_DIR / f"{sermon_id}.jpg"
    with Image.open(source) as image:
        image = image.convert("RGB")
        image.thumbnail(PICTURE_SIZE)
        for quality in (86, 80, 72, 64, 56, 48, 40):
            image.save(target, "JPEG", quality=quality, optimize=True, progressive=True)
            if target.stat().st_size <= PICTURE_BYTES:
                break
    return {"file": f"pictures/{sermon_id}.jpg"}


def _bring(source: Path, target: Path) -> None:
    """Put a recording in a sermon's working folder without a second copy where the disk
    allows it (a hard link), and with a copy where it does not."""
    if target.exists():
        if target.samefile(source):
            return
        target.unlink()
    try:
        os.link(source, target)
    except OSError:
        shutil.copy2(source, target)


def put(record: dict, piece: str, value, *, by: str, tool: str = "", model: str = "",
        at: str | None = None, clear: bool = False, change: bool = False) -> str:
    """Write one piece to a record, keeping the rules. Returns what happened: "set",
    "same", "kept" (a person's word stands), "none" (nothing was found) or "cleared".

    `change` is for a task that takes a piece and hands it back changed (a levelled
    recording, a transcript moved to match a cut). That is the task's whole purpose, so
    it goes ahead even on a piece a person gave, and the piece stays that person's.

    `value` is the piece as a task gives it. The transcript is written to its own file,
    a picture file is copied in compressed, and a recording is noted by its name in
    work/<id>/; the record then points to each."""
    at = at or now()
    sermon_id = record["id"]
    if value is None:
        if clear and piece in record:
            del record[piece]
            (record.get("filled") or {}).pop(piece, None)
            return "cleared"
        return "none"

    if piece in ("places", "wording"):
        prefix = "places" if piece == "places" else "wording"
        places = record.setdefault("places", {})
        outcome = "same"
        for place, given in value.items():
            entry = places.setdefault(place, {})
            keys = ("title", "words") if piece == "wording" else [k for k in given if k not in ("title", "words")]
            changes = {k: given[k] for k in keys if k in given and given[k] is not None and entry.get(k) != given[k]}
            if not changes:
                continue
            persons = _stands(record, f"{prefix}.{place}", any(entry.get(k) for k in changes), by)
            if persons and not change:
                outcome = "kept" if outcome == "same" else outcome
                continue
            entry.update(changes)
            if not persons:
                _note(record, f"{prefix}.{place}", by, tool, model, at)
            outcome = "set"
        return outcome

    present = has(record, piece) if piece != "recording" else "recording" in record
    persons = _stands(record, piece, present, by)
    if persons and not change:
        return "kept"

    if piece == "transcript":
        write_transcript(sermon_id, value)
        stored = {"file": f"transcripts/{sermon_id}.json", "model": value["model"], "duration": value["duration"]}
    elif piece == "picture":
        stored = store_picture(sermon_id, Path(value["file"])) if value.get("file") else {"url": value["url"]}
    elif piece == "recording":
        source = Path(value["file"])
        folder = WORK / sermon_id
        if source.is_absolute() and source.parent.resolve() != folder.resolve():
            folder.mkdir(parents=True, exist_ok=True)
            _bring(source, folder / source.name)
        old = record.get("recording") or {}
        stored = {"file": source.name, "original": value.get("original") or old.get("original") or source.name,
                  "kind": value["kind"]}
        if value.get("duration") is not None:
            stored["duration"] = value["duration"]
    elif piece in ("subtitles", "video"):
        source, folder = Path(value["file"]), WORK / sermon_id
        if source.is_absolute() and source.parent.resolve() != folder.resolve():
            folder.mkdir(parents=True, exist_ok=True)
            _bring(source, folder / source.name)
        stored = {"file": source.name}
    else:
        stored = value

    was = record.get(piece)
    # A file can be new under the same name, so a piece kept as a file is always written.
    in_a_file = piece in ("transcript", "video", "subtitles") or (piece == "picture" and "file" in stored)
    if was == stored and not in_a_file:
        return "same"
    record[piece] = stored
    if not persons:
        _note(record, piece, by, tool, model, at, was=was if by != "person" else None)
    return "set"


def sort_key(record: dict) -> str:
    return record.get("published") or f"{record.get('date', '')}T12:00:00+00:00"
