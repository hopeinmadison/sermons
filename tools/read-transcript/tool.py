"""Read a sermon's transcript: summary, topics, sections, passage, title, and where the
sermon sits in a whole service.

The answer is text in a fixed layout (the summary, then lines such as "Title:" and
"Main:"), which language models keep to more reliably than JSON for this much prose.
`finish` reads it and checks every part before any of it reaches the sermon's record: a
title can be trimmed but never reworded, a time must be one that was shown, and a topic
must be on the church's list or properly proposed.
"""

from __future__ import annotations

import re
from string import Template

from kit import media, tools, topics
from kit.bible import find_refs, narrows
from kit.runner import Refused
from kit.text import clock, marked, paragraphs, seconds

TIDY = """Title: the sermon's title as given, with any Scripture reference removed (for example
"Standing Firm (Ephesians 6)" becomes "Standing Firm") and with any date and the name of
the church, service or programme removed. If that would leave nothing, keep the Scripture
reference as the title (for example "Sunday Service - Nahum - July 5" becomes "Nahum").
Change nothing else: do not reword it or fix its style."""

WRITE = """Title: no title was given with this sermon, so write one. If the preacher names the
sermon, use that name. Otherwise write a short, plain title of 2 to 7 words from the
sermon's main point, in the preacher's own words where you can. No Scripture reference,
date or church name, and nothing clever the preacher did not say."""

LEAVE = """Title: no title was given with this sermon. Write "Title: none"; a person gives it."""

PICTURE = """
Picture title: a picture made for this sermon is attached. If it shows the sermon's own
title, write that title here exactly as it is worded in the picture, in ordinary title
capitals if the picture is all capitals. Leave out any Scripture reference, date, church
name, and a series name shown as well as the sermon's title. If the picture shows only a
series name, a Bible book, or no title at all, write "Picture title: none". Never write a
title that is not in the picture."""

BOUNDS = """
Sermon: this recording is a whole service. Give the time markers where the sermon itself
starts and where it stops, copied from the transcript, as "Sermon: 28:04 | 1:12:53". Start
at the Scripture reading when it leads straight into the sermon, otherwise where the
preacher begins. Include the preacher's own closing prayer. The second marker is the first
paragraph after the sermon (a closing song, communion, the offering, announcements, a
benediction by someone else); write "end" if the sermon runs to the end of the recording.
Leave out the songs, welcome, announcements and prayers before it. Summarize and tag only
the sermon."""


def wants_bounds(job) -> bool:
    return bool(job.settings["whole_service"]) and "bounds" in job.gives


def wants_picture(job) -> bool:
    return job.settings["title_from"] == "picture" and "title" in job.gives and bool(job.needs.get("picture"))


def writes_title(job) -> bool:
    """No title came with the sermon and the church lets the reader write one."""
    return not job.needs.get("title") and job.settings["title_when_missing"] == "write" and "title" in job.gives


def instructions(job, with_picture: bool) -> str:
    preacher = job.settings["preacher"].strip()
    if not preacher.endswith("."):
        preacher += "."
    title_rule = TIDY if job.needs.get("title") else WRITE if writes_title(job) else LEAVE
    return Template(tools.prompt(job.tool)).safe_substitute(
        preacher=preacher,
        title_rule=title_rule,
        picture_rule=PICTURE if with_picture else "",
        bounds_rule=BOUNDS if wants_bounds(job) else "",
        topic_rules=topics.RULES,
        topics=topics.listing(),
    )


def material(job) -> str:
    """The sermon as shown to the reader: its details, then the transcript with a time
    marker on each paragraph (the same paragraphs the website shows)."""
    needs = job.needs
    return (
        f"Title: {needs.get('title') or 'not given'}\nSpeaker: {needs.get('speaker') or 'unknown'}\n"
        f"Passage: {needs.get('passage') or 'not given'}\n"
        f"Length: {clock(needs.get('duration') or needs['transcript']['duration'])}\n\n"
        f"Transcript:\n{marked(needs['transcript']['segments'])}"
    )


def prepare(job) -> dict:
    image = media.picture(job.needs.get("picture")) if wants_picture(job) else None
    if wants_picture(job) and image is None:
        job.log("the sermon's picture could not be had; the title it has is kept")
    return {"instructions": instructions(job, bool(image)), "material": material(job), "image": image}


# Reading the answer ------------------------------------------------------------------


def split_tags(text: str) -> tuple[str, str]:
    """Separate the summary from the lines that follow it."""
    match = re.search(r"^\s*[-*]*\s*\**(title|picture title|anchor|sermon|main|section|new topic)\**\s*:", text, flags=re.I | re.M)
    if not match:
        return text.strip(), ""
    return text[: match.start()].strip(), text[match.start() :]


def details_from_output(text: str, given_title: str, with_picture: bool = False, write: bool = False) -> dict:
    """The Title:, Picture title: and Anchor: lines, checked. Returns any of "title",
    "title_from", "anchor" and "topical".

    A title read from the sermon's picture (only when one was shown) replaces the given one.

    A title is kept only if it differs from the given one and uses no word the given title
    lacks, so the reader can trim a title but never write a new one. Only when the sermon
    came with no title and the church asked for one to be written (`write`) is a new title
    kept. An anchor is kept only if it reads as a Scripture reference."""
    out: dict = {}
    for line in text.splitlines():
        line = line.strip().lstrip("-* ").replace("**", "")
        key, _, value = line.partition(":")
        value = value.strip().strip("\"'")
        if key.lower() == "title" and value and "title" not in out:
            words = lambda t: re.findall(r"[a-z0-9']+", t.lower().replace("’", "'"))
            if value != given_title and words(value) and set(words(value)) <= set(words(given_title)):
                out["title"] = value
            elif write and not given_title and value.lower().rstrip(".") != "none" and len(words(value)) <= 12 and len(value) <= 100:
                out["title"], out["title_from"] = value.rstrip("."), "transcript"
        elif key.lower() == "picture title" and with_picture and "picture" not in out:
            if value.lower().rstrip(".") != "none" and len(value) <= 100 and re.search(r"[A-Za-z]", value):
                out["picture"] = value
        elif key.lower() == "anchor" and value and "anchor" not in out and "topical" not in out:
            if value.lower().rstrip(".") == "topical":
                out["topical"] = True
            else:
                refs = find_refs(value, strict=True)
                if refs:
                    out["anchor"] = "; ".join(r.label for r in refs)
    if "picture" in out:
        out["title"], out["title_from"] = out.pop("picture"), "picture"
    return out


def sermon_bounds(text: str, starts: list[int], duration: float) -> dict | None:
    """The Sermon: line as {"start", "end"} in seconds, or None. Both times must be
    paragraph markers that were shown (or "end"), and the sermon at least five minutes long."""
    for line in text.splitlines():
        line = line.strip().lstrip("-* ").replace("**", "")
        if not line.lower().startswith("sermon:"):
            continue
        parts = [p.strip() for p in line[7:].split("|")]
        if len(parts) != 2:
            return None
        to_end = parts[1].lower().strip(" .[]") == "end"
        start = seconds(parts[0])
        end = int(duration) if to_end else seconds(parts[1])
        if start in starts and (to_end or end in starts) and end - start >= 300:
            return {"start": start, "end": end}
        return None
    return None


def finish(job, text: str) -> dict:
    """The answer as the task's pieces. Each piece is the checked value, or None when the
    answer did not give one that passed."""
    summary, tag_text = split_tags(text)
    if not summary:
        raise Refused(["the answer has no summary: it should begin with 2 to 4 sentences of plain prose."])
    needs = job.needs
    segments = needs["transcript"]["segments"]
    starts = [p["t"] for p in paragraphs(segments)]
    given_title, given_passage = needs.get("title") or "", needs.get("passage") or ""
    details = details_from_output(tag_text, given_title, wants_picture(job), writes_title(job))
    tags = topics.tags_from_output(tag_text, starts, add_new=bool(job.settings["new_topics"]))

    passage, topical = given_passage or None, None
    if not given_passage:
        passage = details.get("anchor")
        topical = True if not passage and details.get("topical") else (False if passage else None)
    elif narrows(details.get("anchor", ""), given_passage):
        passage = details["anchor"]
    out = {
        "summary": summary,
        "topics": tags["topics"] or None,
        "sections": tags["sections"],
        "passage": passage,
        "topical": topical,
        "title": details.get("title") or given_title or None,
        "bounds": sermon_bounds(tag_text, starts, needs.get("duration") or needs["transcript"]["duration"]) if wants_bounds(job) else None,
    }
    return {piece: value for piece, value in out.items() if piece in job.gives}
