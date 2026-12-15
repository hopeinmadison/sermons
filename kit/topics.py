"""The topic list sermons are tagged from (data/topics.json), and the rules for tagging.

data/topics.json is a list of groups: {"group": ..., "topics": [{"name": ..., "about": ..., "synonyms": [...]}]}. "about" is the
one-line description shown on the site; "synonyms" are other words people search for, which
lead to the topic and to the sermons tagged with it.

The list is fixed so that tags stay consistent, but it can grow: when no listed topic fits a
sermon, the tagger may propose a new one, which is added to the "Other" group.
"""

from __future__ import annotations

import json
import re

from . import DATA
from .records import write_json
from .text import seconds as _seconds

TOPICS_FILE = DATA / "topics.json"
NEW_GROUP = "Other"

RULES = """Tag the sermon with topics so people can find sermons, and parts of sermons, by subject. \
The transcript has a time marker like [12:34] at the start of each paragraph.

Give two kinds of tag, using topics from the list below.

MAIN topics: what the sermon as a whole is about - its main point, or a subject that runs \
through most of it. Usually 1 to 3.

SECTION topics: a subject that is not a main topic but gets sustained, focused teaching for \
one stretch of the sermon, at least about 2 minutes long. A subject confined to one stretch \
is a section, not a main topic, even when that stretch is long. Give the marker where the \
stretch starts and the marker where the next subject begins (the end). Someone who jumps to \
the start should land where the preacher turns to that subject. Most sermons have 0 to 4 \
sections. Passing mentions, single illustrations, opening and closing prayers, and brief \
closing applications are not sections.

Rules:
- Use topic names exactly as written in the list.
- Do not list a topic as both main and section.
- Nearly every sermon mentions the gospel, grace, sin and sharing the gospel; tag those only \
when they meet the tests above.
- Use only markers that appear in the transcript.
- If no listed topic fits something that deserves a tag, and only then, create a new topic: \
a short plain name (1 to 4 words) a churchgoer would look for and that other sermons could \
share. Never create one that overlaps a listed topic. Describe it on its own "New topic:" \
line, with 6 to 10 synonyms: other words or short phrases someone might search for to find \
it, including the struggle as well as the virtue (for a topic on purity: lust, pornography).

Output the tags in exactly this format:
Main: Topic; Topic
Section: Topic | start marker | end marker | 5-10 word description of what is taught there
New topic: Name | one-sentence description | synonym, synonym, synonym"""


def groups() -> list[dict]:
    return json.loads(TOPICS_FILE.read_text(encoding="utf-8"))


def names() -> list[str]:
    return [t["name"] for g in groups() for t in g["topics"]]


def listing() -> str:
    """The list as shown to the tagger: one topic per line with its description."""
    lines = []
    for g in groups():
        if g["topics"]:
            lines.append(f"{g['group']}:")
            lines += [f"- {t['name']}" + (f" ({t['about']})" if t.get("about") else "") for t in g["topics"]]
    return "\n".join(lines)


def topic_slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower().replace("'", "").replace("’", "")).strip("-")


def _key(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", name.lower().replace("’", "'").replace("'", "")).strip()


def synonyms() -> dict[str, list[str]]:
    return {t["name"]: t.get("synonyms", []) for g in groups() for t in g["topics"]}


def new_topic_details(text: str) -> dict[str, dict]:
    """Read 'New topic: Name | description | synonyms' lines from tagger output."""
    found = {}
    for line in re.findall(r"^\s*\**new topic\**\s*:\**(.*)$", text, flags=re.I | re.M):
        parts = [p.strip(" *") for p in line.split("|")]
        if parts and parts[0]:
            found[_key(parts[0])] = {
                "about": parts[1] if len(parts) > 1 else "",
                "synonyms": [w.strip() for w in parts[2].split(",") if w.strip()] if len(parts) > 2 else [],
            }
    return found


def resolve(wanted: list[str], add_new: bool = True, details: dict[str, dict] | None = None) -> list[str]:
    """Map tagger output onto the list's exact names. Unknown names are added to the list
    (under "Other") when add_new is set, and dropped otherwise. `details` is the result of
    new_topic_details(), giving a new topic its description and synonyms."""
    data = groups()
    known = {_key(t["name"]): t["name"] for g in data for t in g["topics"]}
    out, added = [], False
    for raw in wanted:
        name = re.sub(r"\s+", " ", raw).strip(" .\"'*-")
        if not name or len(name) > 40:
            continue
        topic = known.get(_key(name))
        if topic is None:
            if not add_new:
                continue
            topic = name
            other = next((g for g in data if g["group"] == NEW_GROUP), None)
            if other is None:
                other = {"group": NEW_GROUP, "topics": []}
                data.append(other)
            extra = (details or {}).get(_key(topic), {})
            other["topics"].append(
                {"name": topic, "about": extra.get("about", ""), "synonyms": extra.get("synonyms", [])}
            )
            known[_key(topic)] = topic
            added = True
        if topic not in out:
            out.append(topic)
    if added:
        write_json(TOPICS_FILE, data)
    return out


def tags_from_output(text: str, starts: list[int], add_new: bool = True) -> dict:
    """Turn tagger output (Main:/Section:/New topic: lines) into {"topics": [...], "sections": [...]}.

    `starts` are the paragraph start times that were shown as markers. A section whose start
    isn't one of them is dropped, so a made-up time can never reach the site."""
    details = new_topic_details(text)
    main: list[str] = []
    sections: list[dict] = []
    for line in text.splitlines():
        line = line.strip().lstrip("-* ").replace("**", "")
        if line.lower().startswith("main:"):
            main = resolve(line[5:].split(";"), add_new, details)
        elif line.lower().startswith("section:"):
            parts = [p.strip() for p in line[8:].split("|")]
            if len(parts) < 3:
                continue
            start, end = _seconds(parts[1]), _seconds(parts[2])
            topic = resolve([parts[0]], add_new, details)
            if not topic or start not in starts or topic[0] in main:
                continue
            if end is None or end <= start:
                later = [t for t in starts if t >= start + 120]
                end = later[0] if later else start + 180
            if any(s["topic"] == topic[0] and s["start"] == start for s in sections):
                continue
            sections.append({"topic": topic[0], "start": start, "end": end, "note": parts[3].rstrip(".") if len(parts) > 3 else ""})
    return {"topics": main, "sections": sorted(sections, key=lambda s: s["start"])}
