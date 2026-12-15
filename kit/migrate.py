"""Bring a church from the earlier layout to this one.

    uv run kit migrate --dry-run     say what would change, and change nothing
    uv run kit migrate               do it

The earlier layout kept every tool's settings in church.toml, a sermon's summary in its
own file in data/summaries/, a person's corrections in data/overrides.json, and no note
of what filled each piece. This one keeps:

- church.toml for the church and its look, and config/<tool>.toml for each tool;
- everything about a sermon in its record, with `filled` saying what gave each piece.
  The summary file is folded in, the corrections are applied as a person's word, and
  where a sermon is posted moves into `places`;
- each transcript with one sentence on a line;
- a flow in flows/ that is the job the church was already doing, with each sermon's
  record noting the steps that were done before the move.

It can be run again safely: a record that is already in the new format is left alone.
"""

from __future__ import annotations

import json
import re
import shutil
import tomllib
from pathlib import Path

from . import CONFIG, DATA, FLOWS, ROOT, SERMON_DIR, TRANSCRIPT_DIR
from . import records
from .bible import narrows
from .details import https
from .settings import CHURCH_TOML, MOVED, merge

SUMMARY_DIR = DATA / "summaries"
OVERRIDES = DATA / "overrides.json"
NOTE = "done before the move to data format 2"

# What the earlier church.toml took when a key was left out.
OLD_DEFAULTS = {
    "weekly": {"run_by": "actions"},
    "site": {"credit": True},
    "source": {"listen_label": "", "listen_url": "", "speaker": ""},
    "bible": {
        "display": "bsb",
        "display_name": "Berean Standard Bible",
        "display_abbreviation": "BSB",
        "display_url": "https://berean.bible",
        "display_license": "public domain",
        "match": ["bsb", "kjv", "asv"],
        "link": {"label": "", "url": "", "note": ""},
    },
    "transcription": {"provider": "whisper", "model": "large-v3-turbo", "hint": ""},
    "inference": {"provider": "gemini", "model": "gemini-4-hydrogen", "tasks": {}},
    "summarize": {
        "preacher": "by first name only, and never use a title such as Pastor, Elder, Brother or Dr.",
        "title_from": "details",
    },
    "features": {"sermon_only": False},
}
# Keys of the earlier record that have a new home. Anything else is carried over as it is.
OLD_RECORD_KEYS = {
    "id", "guid", "title", "date", "published", "speaker", "passage", "summary", "duration", "audio_url",
    "audio_bytes", "link", "image", "youtube_id", "published_to", "source_file", "sermon", "hidden", "transcript_note",
}
_VIDEO = {".mp4", ".mov", ".mkv", ".m4v", ".avi", ".webm", ".mts"}


# Settings ----------------------------------------------------------------------------


def _toml(value) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, list):
        return "[" + ", ".join(_toml(v) for v in value) + "]"
    return json.dumps(str(value), ensure_ascii=False)


def config_text(tool: str, values: dict) -> str:
    """A tool's settings file: plain keys first, then one table for each group."""
    lines = [
        f"# This church's settings for the tool `{tool}`. Anything left out takes the tool's default.",
        f"# `uv run kit tool {tool}` shows every setting, what it means and what is in force.",
        "",
    ]
    lines += [f"{key} = {_toml(value)}" for key, value in values.items() if not isinstance(value, dict)]
    for key, table in values.items():
        if not isinstance(table, dict):
            continue
        plain = [f"{k} = {_toml(v)}" for k, v in table.items() if not isinstance(v, dict)]
        if plain:
            lines += ["", f"[{key}]", *plain]
        for k, inner in table.items():
            if isinstance(inner, dict):
                lines += ["", f"[{key}.{k}]"] + [f"{name} = {_toml(v)}" for name, v in inner.items()]
    return "\n".join(lines) + "\n"


# The settings files the kit itself comes with, by what marks each as still the example.
# A church that updates from the earlier layout gets them in the merge, before its own
# settings have been moved out of church.toml.
EXAMPLES = {"sermon-index": {"title": "Grace Community Church Sermons", "url": "https://sermons.example.org"}}


def is_example(tool: str, path: Path) -> bool:
    """Whether a file in config/ is the one the kit comes with, untouched where it counts."""
    marks = EXAMPLES.get(tool)
    if not marks:
        return False
    try:
        held = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return False
    return all(held.get(key) == value for key, value in marks.items())


def configs(old: dict) -> dict[str, dict]:
    """Each tool's settings file, from the earlier church.toml: only what the church set
    differently from the tool's default, and what a tool cannot work without."""
    defaults = OLD_DEFAULTS
    source, out = old["source"], {}
    youtube = source.get("type") == "youtube"

    site = {"title": old["site"].get("title", ""), "url": old["site"].get("url", "")}
    label, url = source.get("listen_label", ""), source.get("listen_url", "")
    if youtube:
        from urllib.parse import parse_qs, urlparse

        playlist = source.get("playlist", "")
        if "list=" in playlist:
            playlist = parse_qs(urlparse(playlist if "://" in playlist else f"https://{playlist}").query).get("list", [""])[0]
        label = label or "YouTube"
        url = url or (f"https://www.youtube.com/playlist?list={playlist}" if playlist else "")
    if label:
        site["listen_label"] = label
    if url:
        site["listen_url"] = url
    if not old["site"].get("credit", True):
        site["credit"] = False
    bible = {k: v for k, v in old["bible"].items() if k != "link" and v != defaults["bible"][k]}
    link = {k: v for k, v in old["bible"].get("link", {}).items() if v}
    if link:
        bible["link"] = link
    if bible:
        site["bible"] = bible
    out["sermon-index"] = site

    speaker = {"speaker": source["speaker"]} if source.get("speaker") else {}
    if youtube:
        out["import-youtube"] = {"playlist": source.get("playlist", ""), **speaker}
    else:
        out["import-podcast"] = {"feed": source.get("feed_url", ""), **speaker}

    heard = {k: v for k, v in old["transcription"].items() if k in ("model", "hint") and v != defaults["transcription"][k]}
    if heard:
        out["transcribe"] = heard

    read: dict = {}
    if old["summarize"]["preacher"] != defaults["summarize"]["preacher"]:
        read["preacher"] = old["summarize"]["preacher"]
    if old["summarize"]["title_from"] == "image":
        read["title_from"] = "picture"
    if old["features"]["sermon_only"]:
        read["whole_service"] = True
    chosen = merge({"provider": old["inference"]["provider"], "model": old["inference"]["model"]},
                   old["inference"].get("tasks", {}).get("summarize", {}))
    if chosen["provider"] == "gemini":
        read["answered_by"] = "gemini"
        if chosen["model"] != defaults["inference"]["model"]:
            read["model"] = chosen["model"]
    elif chosen["model"] != defaults["inference"]["model"]:
        read["model"] = chosen["model"]  # with an agent, a label saved with each answer
    if read:
        out["read-transcript"] = read
    return out


HEADER = """# This church's settings: who the church is, and how its pages and pictures look.
# Keys marked "required" must be set. Any other key can be left out to use its default.
#
# Each tool has its own settings in config/<tool>.toml. `uv run kit tools` lists the
# tools, and docs/settings.md explains both files.

# Version of this file's layout. Do not change it by hand.
schema = 2
"""


def church_text(text: str) -> str:
    """The earlier church.toml with the sections that moved to config/ taken out, each
    with the comments written above it and inside it."""
    lines = text.replace("\r\n", "\n").split("\n")
    header = re.compile(r"^\[([^\]]+)\]\s*(?:#.*)?$")
    schema = next((i for i, line in enumerate(lines) if re.match(r"^schema\s*=", line)), None)
    starts = []  # (first line of the block, section name)
    for i, line in enumerate(lines):
        found = header.match(line)
        if not found:
            continue
        first = i
        while first > 0 and lines[first - 1].startswith("#"):
            first -= 1  # comments sitting right on top of a section belong to it
        starts.append((first, found[1]))
    if not starts:
        return text
    kept = [HEADER] if schema is not None else ["\n".join(lines[: starts[0][0]])]
    for n, (first, name) in enumerate(starts):
        last = starts[n + 1][0] if n + 1 < len(starts) else len(lines)
        if name.split(".")[0] not in MOVED:
            kept.append("\n".join(lines[first:last]).rstrip("\n") + "\n")
    out = "\n".join(kept).rstrip("\n") + "\n"
    out = out.replace("tools/sermon-index/sermons/templates/", "products/sermon-index/templates/")
    out = out.replace("tools/sermon-index/sermons/static/", "products/sermon-index/static/")
    return re.sub(r"\n{3,}", "\n\n", out)


# The flow ----------------------------------------------------------------------------


def flow_text(import_tool: str) -> str:
    where = "podcast feed" if import_tool == "import-podcast" else "YouTube playlist"
    return f'''title = "Website from what is already posted"
about = "Every sermon in the church's {where} gets a transcript, a summary and topics, and a page on the website."
starts = "Whenever a new sermon has been posted, run `uv run kit go --start`. It finds new sermons and does every step that code can do. `uv run kit next` then says what is left, and for whom."

[steps.import]
tool = "{import_tool}"

[steps.fetch]
tool = "fetch-recording"
after = ["import"]

[steps.transcribe]
tool = "transcribe"
after = ["fetch"]

[steps.read]
tool = "read-transcript"
after = ["transcribe"]

[steps.publish]
tool = "push-to-github"
after = ["read"]
note = "Leave this step out if someone commits and pushes the church's folder by hand."
'''


# Records -----------------------------------------------------------------------------


def convert(old: dict, stored: dict, corrected: set[str], transcript: dict | None, ctx: dict) -> dict:
    """One sermon's earlier record, summary file and corrections as a record in the new
    format. `corrected` holds the keys a person set in overrides.json."""
    at, tool, place = ctx["at"], ctx["import_tool"], ctx["place"]
    new: dict = {"id": old["id"]}
    filled: dict = {}

    def by_tool(name: str = tool, **more) -> dict:
        return {"by": "tool", "tool": name, "at": at, **more}

    def take(piece: str, value, old_key: str | None = None) -> None:
        if value in (None, "", [], {}, 0):
            return
        new[piece] = value
        if (old_key or piece) not in corrected:
            filled[piece] = by_tool()

    take("title", old.get("title"))
    take("date", old.get("date"))
    take("speaker", old.get("speaker") or ctx["speaker"])
    take("passage", old.get("passage"))
    take("description", old.get("summary"), "summary")
    take("duration", old.get("duration"))
    take("published", old.get("published"))
    picture = https(old.get("image") or "")
    if picture.startswith("https://"):
        take("picture", {"url": picture}, "image")

    # Where it is posted.
    places: dict = {}
    video_id = old.get("youtube_id") or ""
    if ctx["youtube"]:
        video_id = video_id or old.get("guid", "")
        entry = {"id": video_id, "url": https(old.get("link") or "") or f"https://www.youtube.com/watch?v={video_id}"}
    else:
        entry = {"id": old.get("guid", "")}
        if https(old.get("link") or "").startswith("https://"):
            entry["url"] = https(old["link"])
        if https(old.get("audio_url") or "").startswith("https://"):
            entry["audio"] = https(old["audio_url"])
        if old.get("audio_bytes"):
            entry["bytes"] = int(old["audio_bytes"])
    if old.get("published"):
        entry["at"] = old["published"]
    places[place] = {k: v for k, v in entry.items() if v not in ("", None)}
    filled[f"places.{place}"] = by_tool()
    posted = {name: https(url) for name, url in (old.get("published_to") or {}).items() if isinstance(url, str)}
    if video_id and not ctx["youtube"]:  # a podcast sermon that is on YouTube as well
        places["youtube"] = {"id": video_id, "url": posted.pop("youtube", "") or f"https://www.youtube.com/watch?v={video_id}"}
        if "youtube_id" not in corrected:
            filled["places.youtube"] = {"by": "agent", "tool": "", "at": at}
    for name, url in posted.items():
        if not url.startswith("https://") or any(p.get("url") == url for p in places.values()):
            continue  # the same page as a place already written
        places.setdefault(name, {})["url"] = url
        filled.setdefault(f"places.{name}", {"by": "agent", "tool": "", "at": at})
    new["places"] = places

    if old.get("source_file"):
        name = str(old["source_file"])
        new["recording"] = {"file": name, "original": name, "kind": "video" if Path(name).suffix.lower() in _VIDEO else "audio"}
        filled["recording"] = {"by": "agent", "tool": "", "at": at}
    if old.get("hidden"):
        new["hidden"] = True
    if old.get("transcript_note"):
        new["note"] = old["transcript_note"]

    # The summary file, folded in.
    if stored:
        model = stored.get("model", "")

        def by_agent(**more) -> dict:
            return {"by": "agent", "tool": "read-transcript", "at": at, **({"model": model} if model else {}), **more}

        if stored.get("summary"):
            new["summary"], filled["summary"] = stored["summary"], by_agent()
        if stored.get("title") and stored["title"] != new.get("title") and "title" not in corrected:
            filled["title"] = by_agent(**({"was": new["title"]} if new.get("title") else {}))
            new["title"] = stored["title"]
        anchor, passage = stored.get("anchor", ""), new.get("passage", "")
        if not passage:
            if anchor:
                new["passage"], filled["passage"] = anchor, by_agent()
            elif stored.get("topical"):
                new["topical"], filled["topical"] = True, by_agent()
        elif anchor and narrows(anchor, passage) and "passage" not in corrected:
            new["passage"], filled["passage"] = anchor, by_agent(was=passage)
        if stored.get("topics"):
            new["topics"], filled["topics"] = stored["topics"], by_agent()
        sections = [s for s in stored.get("sections") or [] if s.get("start", 0) < s.get("end", 0)]
        if sections:
            new["sections"], filled["sections"] = sections, by_agent()
        if ctx["whole_service"] and stored.get("sermon") and "sermon" not in old:
            new["bounds"], filled["bounds"] = stored["sermon"], by_agent()
    if ctx["whole_service"] and isinstance(old.get("sermon"), dict):
        new["bounds"] = old["sermon"]  # a person's correction
    bounds = new.get("bounds")
    if bounds is not None and not 0 <= bounds.get("start", -1) < bounds.get("end", 0):
        new.pop("bounds")
        filled.pop("bounds", None)

    steps = {"import": {"at": at, "tool": tool, "by": "tool", "note": NOTE}}
    if transcript:
        new["transcript"] = {"file": f"transcripts/{old['id']}.json", "model": transcript.get("model", ""),
                             "duration": transcript.get("duration", 0)}
        filled["transcript"] = by_tool("transcribe")
        steps["fetch"] = {"at": at, "tool": "fetch-recording", "by": "tool", "note": NOTE}
        steps["transcribe"] = {"at": at, "tool": "transcribe", "by": "tool", "note": NOTE}
    if stored.get("summary"):
        steps["read"] = {"at": at, "tool": "read-transcript", "by": "agent", "note": NOTE}
        steps["publish"] = {"at": at, "tool": "push-to-github", "by": "tool", "note": NOTE}
    new["flow"] = {"name": ctx["flow"], "steps": steps}
    if {"fetch", "transcribe", "read", "publish"} <= steps.keys():
        new["flow"]["finished"] = at
    new["filled"] = filled
    new.update({key: value for key, value in old.items() if key not in OLD_RECORD_KEYS})
    return records.ordered(new)


def old_transcript(path: Path) -> bool:
    """True for a transcript written the earlier way, with each number on its own line."""
    with path.open(encoding="utf-8") as file:
        lines = [file.readline() for _ in range(5)]
    return lines[4].strip() == "["


def is_old(record: dict) -> bool:
    return "places" not in record and any(key in record for key in ("guid", "audio_url", "link", "youtube_id"))


# What a church made for itself moves to custom/ -------------------------------------


def _only_cache(folder: Path) -> bool:
    return all(p.name == "__pycache__" or "__pycache__" in p.parts for p in folder.rglob("*"))


def own_tools() -> list[Path]:
    """Folders in tools/ that did not come with the kit: a church's own, from before
    custom/ existed."""
    from .check import KIT_TOOLS, WAS_A_TOOL

    base = ROOT / "tools"
    if not base.is_dir():
        return []
    return [p for p in sorted(base.iterdir())
            if p.is_dir() and p.name not in KIT_TOOLS and p.name not in WAS_A_TOOL and p.name != "__pycache__" and not _only_cache(p)]


def move_custom(dry_run: bool) -> bool:
    """Move a church's own tools from tools/ to custom/tools/, and call them custom-<name>
    everywhere they are named. Returns whether there was anything to do."""
    from . import CUSTOM, CUSTOM_PREFIX

    def say(line: str) -> None:
        print(("would: " if dry_run else "") + line)

    did = False
    stale = ROOT / "tools" / "sermon-index"  # the website is a product now; only caches are left behind
    if stale.is_dir() and _only_cache(stale) and not dry_run:
        shutil.rmtree(stale)
    for name in ("church.toml", "config/sermon-index.toml"):
        path = ROOT / name
        if path.exists() and "tools/sermon-index/" in (text := path.read_text(encoding="utf-8")):
            did = True
            say(f"point {name} at products/sermon-index/, where the website's files now are")
            if not dry_run:
                path.write_text(text.replace("tools/sermon-index/", "products/sermon-index/"), encoding="utf-8", newline="\n")
    moved = own_tools()
    for folder in moved:
        did = True
        old, new = folder.name, CUSTOM_PREFIX + folder.name
        say(f"move tools/{old}/ to custom/tools/{old}/. It is called {new} from now on")
        if not (folder / "tool.toml").exists():
            print(f"note: tools/{old}/ has no tool.toml, so it is not a tool yet and no flow can name it. Give it one, "
                  "for one of the kit's tasks or a task of your own in custom/tasks/ (docs/custom.md).")
        renames = [(CONFIG / f"{old}.toml", CONFIG / f"{new}.toml"), (CONFIG / f"{old}.prompt.md", CONFIG / f"{new}.prompt.md"),
                   (ROOT / "resources" / old, ROOT / "resources" / new)]
        for was, now in renames:
            if was.exists():
                say(f"rename {was.relative_to(ROOT).as_posix()} to {now.relative_to(ROOT).as_posix()}")
        if dry_run:
            continue
        (CUSTOM / "tools").mkdir(parents=True, exist_ok=True)
        shutil.move(str(folder), str(CUSTOM / "tools" / old))
        for was, now in renames:
            if was.exists():
                was.rename(now)
    names = {p.name for p in moved}
    if names:
        named = re.compile(r'''^(\s*tool\s*=\s*)(["\'])(''' + "|".join(map(re.escape, sorted(names))) + r''')\2''', re.M)
        for path in sorted(FLOWS.glob("*.toml")):
            text = path.read_text(encoding="utf-8")
            new_text = named.sub(lambda m: f"{m[1]}{m[2]}{CUSTOM_PREFIX}{m[3]}{m[2]}", text)
            if new_text != text:
                say(f"name them so in flows/{path.name}")
                if not dry_run:
                    path.write_text(new_text, encoding="utf-8", newline="\n")
        touched = 0
        for path in sorted(SERMON_DIR.glob("*.json")):
            record = json.loads(path.read_text(encoding="utf-8"))
            notes = [*(record.get("filled") or {}).values(), *((record.get("flow") or {}).get("steps") or {}).values()]
            mine = [n for n in notes if isinstance(n, dict) and n.get("tool") in names]
            for note in mine:
                note["tool"] = CUSTOM_PREFIX + note["tool"]
            if mine:
                touched += 1
                if not dry_run:
                    records.save(record)
        if touched:
            say(f"name them so in {touched} sermons' records")
    return did


# The whole move ----------------------------------------------------------------------


def main(dry_run: bool = False) -> int:
    if not CHURCH_TOML.exists():
        raise SystemExit(f"{CHURCH_TOML} not found. Run this from the church's folder.")
    text = CHURCH_TOML.read_text(encoding="utf-8")
    raw = tomllib.loads(text)
    old_settings = raw.get("schema") == 1 or any(name in raw for name in MOVED)
    sermon_files = sorted(SERMON_DIR.glob("*.json"))
    old_transcripts = [p for p in sorted(TRANSCRIPT_DIR.glob("*.json")) if old_transcript(p)]
    old_data = (SUMMARY_DIR.is_dir() or OVERRIDES.exists() or bool(old_transcripts)
                or (records.data_format() is None and bool(sermon_files)))
    if not old_settings and not old_data:
        did = move_custom(dry_run)
        if records.data_format() is None:
            if not dry_run:
                records.mark_format()
            print("Marked the data as format 2.")
        if not did:
            print("Nothing to move: this church is already in the new layout.")
        elif dry_run:
            print("Nothing was changed. Run `uv run kit migrate` to do it.")
        else:
            _write_pages()
            print("Done. Now run `uv run kit check`, then `uv run kit build` and look at the site before pushing.")
        return 0

    def say(line: str) -> None:
        print(("would: " if dry_run else "") + line)

    if old_settings:
        old = merge(OLD_DEFAULTS, raw)
        if old["source"].get("type") not in ("rss", "youtube"):
            raise SystemExit("church.toml: [source] type should be \"rss\" or \"youtube\"; the settings cannot be moved until it is.")
    else:  # the settings were moved on an earlier run that stopped before the data
        youtube = (CONFIG / "import-youtube.toml").exists()
        old = merge(OLD_DEFAULTS, {"source": {"type": "youtube" if youtube else "rss"}})
        for name, key in (("import-youtube", "speaker"), ("import-podcast", "speaker")):
            path = CONFIG / f"{name}.toml"
            if path.exists():
                old["source"]["speaker"] = tomllib.loads(path.read_text(encoding="utf-8")).get(key, "")
        path = CONFIG / "read-transcript.toml"
        if path.exists():
            old["features"]["sermon_only"] = bool(tomllib.loads(path.read_text(encoding="utf-8")).get("whole_service"))
    youtube = old["source"]["type"] == "youtube"
    import_tool = "import-youtube" if youtube else "import-podcast"
    ctx = {
        "at": records.now(), "import_tool": import_tool, "place": "youtube" if youtube else "podcast", "youtube": youtube,
        "speaker": old["source"].get("speaker", ""), "whole_service": bool(old["features"]["sermon_only"]), "flow": "website",
    }

    # 1. Settings.
    if old_settings:
        for tool, values in configs(old).items():
            path = CONFIG / f"{tool}.toml"
            if path.exists() and not is_example(tool, path):
                say(f"leave config/{tool}.toml as it is (it already exists)")
                continue
            if path.exists():  # it came with the newer kit when the church updated
                say(f"replace config/{tool}.toml, which holds the kit's examples, with this church's settings ({', '.join(values)})")
            else:
                say(f"write config/{tool}.toml ({', '.join(values)})")
            if not dry_run:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(config_text(tool, values), encoding="utf-8", newline="\n")
    flow_path = FLOWS / "website.toml"
    if not flow_path.exists() and not list(FLOWS.glob("*.toml")):
        say("write flows/website.toml: the job this church was already doing, as a flow")
        if not dry_run:
            flow_path.parent.mkdir(parents=True, exist_ok=True)
            flow_path.write_text(flow_text(import_tool), encoding="utf-8", newline="\n")

    # 2. Sermon data.
    corrections = json.loads(OVERRIDES.read_text(encoding="utf-8")) if OVERRIDES.exists() else {}
    moved = folded = rewritten = 0
    unknown = [sermon_id for sermon_id in corrections if not (SERMON_DIR / f"{sermon_id}.json").exists()]
    for path in sermon_files:
        record = json.loads(path.read_text(encoding="utf-8"))
        if not is_old(record):
            continue
        correction = corrections.get(record["id"], {})
        record = {**record, **correction}  # corrections were applied at each sync; make sure of it
        summary_path = SUMMARY_DIR / f"{record['id']}.json"
        stored = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}
        transcript_path = TRANSCRIPT_DIR / f"{record['id']}.json"
        transcript = json.loads(transcript_path.read_text(encoding="utf-8")) if transcript_path.exists() else None
        new = convert(record, stored, set(correction), transcript, ctx)
        moved, folded = moved + 1, folded + bool(stored)
        if not dry_run:
            records.save(new)
    for path in old_transcripts:
        rewritten += 1
        if not dry_run:
            records.write_transcript(path.stem, json.loads(path.read_text(encoding="utf-8")))
    say(f"move {moved} sermon records to the new format ({folded} with their summary folded in)")
    say(f"rewrite {rewritten} transcripts with one sentence on a line")
    if corrections:
        say(f"apply the corrections in data/overrides.json to {len(corrections) - len(unknown)} sermons as a person's word, and remove the file")
    for sermon_id in unknown:
        print(f"note: data/overrides.json names {sermon_id}, which has no record. Its corrections are dropped.")
    if SUMMARY_DIR.is_dir():
        say("remove data/summaries/ (every summary is in its sermon's record now)")
    if not ctx["whole_service"] and any("sermon" in c for c in corrections.values()):
        print("note: some corrections give a sermon's start and end, but finding the sermon in a whole service was "
              "turned off, so they are not carried over.")
    if not dry_run:
        if SUMMARY_DIR.is_dir():
            shutil.rmtree(SUMMARY_DIR)
        OVERRIDES.unlink(missing_ok=True)
        records.mark_format()

    # 3. church.toml last, so a run that stops early can be run again.
    if old_settings:
        say("rewrite church.toml: [church] and [branding] stay, the tools' sections go, schema becomes 2")
        if not dry_run:
            CHURCH_TOML.write_text(church_text(text), encoding="utf-8", newline="\n")
        if old["weekly"]["run_by"] == "actions":
            print("note: GitHub used to find, transcribe and summarize new sermons by itself on a schedule. The kit no "
                  "longer ships that schedule: GitHub rebuilds the website when something is pushed, and nothing else. "
                  "docs/on-a-schedule.md shows how to have GitHub run a flow on a clock again.")

    if (ROOT / "agent" / "flow.md").exists():
        print("note: agent/flow.md described the work step by step. The flow in flows/ is the job now, and nothing "
              "reads agent/flow.md. Write its steps into a flow with the church (docs/your-own-flow.md), move what it "
              "says about each tool into config/, then delete it.")
    if (ROOT / "agent" / "tools").is_dir():
        print("note: agent/tools/ holds tools the agent wrote. A church's own tools now live in custom/tools/, "
              "each in a folder with a tool.toml (docs/custom.md). Move them there.")
    move_custom(dry_run)

    if dry_run:
        print("Nothing was changed. Run `uv run kit migrate` to do it.")
        return 0
    _write_pages()
    print("Done. Now run `uv run kit check`, then `uv run kit build` and look at the site before pushing.")
    return 0


def _write_pages() -> None:
    """Write the flows' pages with the new settings and names in force."""
    from . import contracts, flows, settings, tools

    settings.settings.cache_clear()
    tools.config.cache_clear()
    tools.every.cache_clear()
    contracts.pieces.cache_clear()
    contracts.tasks.cache_clear()
    for cached in (getattr(flows, "every", None), getattr(flows, "get", None)):
        if hasattr(cached, "cache_clear"):
            cached.cache_clear()
    for path in flows.write_pages():
        print(f"wrote {flows.name_of(path)}")
