"""Build the static site into dist/ from the church's sermon data, and index it with Pagefind."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

from jinja2 import ChoiceLoader, Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup, escape

from kit import DATA, DIST, ROOT
from kit import contracts, products, records, topics
from kit.bible import BOOK_NAMES, CHAPTERS, TESTAMENT, Ref, book_aliases, find_refs, slug
from kit.settings import ConfigError, settings
from kit.text import clock, paragraphs
from kit.themes import style_variables

from .readings import bible, find_readings

HERE = Path(__file__).parent


def site() -> dict:
    """The website's settings in force: its defaults, then config/sermon-index.toml."""
    found = products.settings_for("sermon-index")
    for key in ("title", "url"):
        if not found.get(key):
            raise ConfigError(f"missing '{key}'. The website needs its title and its address.", "config/sermon-index.toml")
    if not found["bible"].get("match"):
        raise ConfigError("[bible] match needs at least one translation.", "config/sermon-index.toml")
    for n, block in enumerate(found.get("blocks") or [], 1):
        if not isinstance(block, dict) or not block.get("title") or not block.get("piece"):
            raise ConfigError(f"block {n} needs a 'title' and the 'piece' it shows.", "config/sermon-index.toml")
        if block["piece"] not in contracts.pieces():
            raise ConfigError(f"block {n} shows {block['piece']!r}, which is not a piece of sermon data. "
                              "`uv run kit pieces` lists them.", "config/sermon-index.toml")
        if block.get("after", "summary") not in BLOCK_PLACES:
            raise ConfigError(f"block {n}: 'after' is {block['after']!r}. It is one of: {', '.join(BLOCK_PLACES)}.",
                              "config/sermon-index.toml")
    return found


# Where on a sermon's page a block of the church's own can go: after this part of it.
BLOCK_PLACES = ("player", "scripture", "summary", "transcript")


def _link(value) -> dict | None:
    if isinstance(value, dict) and isinstance(value.get("url"), str) and value["url"].startswith("https://"):
        return {"url": value["url"], "label": str(value.get("label") or value.get("title") or value["url"])}
    return None


def blocks_for(record: dict, chosen: dict) -> dict[str, list[dict]]:
    """The church's own sections for one sermon's page, by the part each comes after. A
    block shows one piece of the sermon's data: text, a list, a link or a list of links.
    A sermon without the piece does not get the block."""
    out: dict[str, list[dict]] = {place: [] for place in BLOCK_PLACES}
    for block in chosen.get("blocks") or []:
        value = record.get(block["piece"])
        if value in (None, "", [], {}):
            continue
        shown: dict = {"title": block["title"]}
        if isinstance(value, bool):
            shown.update(kind="text", paragraphs=["Yes" if value else "No"])
        elif isinstance(value, (str, int, float)):
            shown.update(kind="text", paragraphs=[p.strip() for p in str(value).split("\n\n") if p.strip()])
        elif _link(value):
            shown.update(kind="links", links=[_link(value)])
        elif isinstance(value, list) and all(_link(v) for v in value):
            shown.update(kind="links", links=[_link(v) for v in value])
        elif isinstance(value, list) and all(isinstance(v, (str, int, float)) for v in value):
            shown.update(kind="list", items=[str(v) for v in value])
        else:
            continue  # a shape a block cannot show; a page template of the church's own can
        out[block.get("after", "summary")].append(shown)
    return out


def long_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d:%B} {d.day}, {d.year}"


def transcript_refs(segments: list[list]) -> list[tuple[Ref, int]]:
    """Scripture references spoken in a transcript, each with its timestamp."""
    text, starts = "", []
    for seg in segments:
        starts.append((len(text), seg[0]))
        text += seg[2] + " "
    found = []
    idx = 0
    for ref in find_refs(text):
        while idx + 1 < len(starts) and starts[idx + 1][0] <= ref.start:
            idx += 1
        found.append((ref, int(starts[idx][1])))
    return found


def ref_attrs(ref: Ref) -> Markup:
    """Link + data attributes that let the page show the passage in a popover."""
    anchor = f"#c{ref.chapter}" if ref.chapter else ""
    packed = "|".join(
        str(x or "") for x in (slug(ref.book), ref.chapter, ref.verse, ref.end_chapter, ref.end_verse)
    )
    return Markup('href="%BASE%scripture/{}/{}" data-r="{}" data-label="{}"').format(
        slug(ref.book), anchor, packed, ref.label
    )


def linkify(text: str) -> Markup:
    """Wrap each reference found in the text in a link that opens the passage."""
    out, pos = [], 0
    for ref in find_refs(text):
        out.append(escape(text[pos : ref.start]))
        out.append(
            Markup('<a class="ref" {}>{}</a>').format(ref_attrs(ref), text[ref.start : ref.end])
        )
        pos = ref.end
    out.append(escape(text[pos:]))
    return Markup("").join(out)


def paragraph_html(indexes: list[int], segments: list[list], readings: dict[int, Ref]) -> Markup:
    """Paragraph text with references linked and Scripture readings tinted."""
    runs: list[list] = []  # [reading Ref or None, text]
    for i in indexes:
        ref, text = readings.get(i), segments[i][2]
        last = runs[-1] if runs else None
        if last and ref is None and last[0] is None:
            last[1] += " " + text
        elif last and ref and last[0] and (last[0].book, last[0].chapter) == (ref.book, ref.chapter):
            first = min(last[0].verse, ref.verse)
            end = max(last[0].end_verse or last[0].verse, ref.end_verse or ref.verse)
            last[0] = Ref(ref.book, ref.chapter, first, None, end if end > first else None)
            last[1] += " " + text
        else:
            runs.append([ref, text])
    parts = []
    for ref, text in runs:
        if ref is None:
            parts.append(linkify(text))
        else:
            parts.append(
                Markup(
                    '<span class="reading">{}</span>'
                    '<a class="rtag" data-pagefind-ignore title="Scripture reading" {}>{}</a>'
                ).format(linkify(text), ref_attrs(ref), ref.label)
            )
    return Markup(" ").join(parts)


def passage_text(refs: list[Ref], limit: int = 60) -> list[dict]:
    """Text of a sermon's passage in the displayed translation, as blocks of numbered verses."""
    text = bible(site()["bible"]["display"])
    blocks = []
    for ref in refs:
        verses = []
        for ch in ref.chapters:
            chapter = text.get(ref.book, [])[ch - 1 : ch]
            for n, verse in enumerate(chapter[0] if chapter else [], 1):
                if ref.verse is not None:
                    last_chapter = ref.end_chapter or ref.chapter
                    if ch == ref.chapter and n < ref.verse:
                        continue
                    end = ref.end_verse or (ref.verse if not ref.end_chapter else None)
                    if ch == last_chapter and end and n > end:
                        continue
                if verse:
                    verses.append({"n": n if len(ref.chapters) == 1 else f"{ch}:{n}", "text": verse})
        if verses:
            blocks.append(
                {"ref": ref, "verses": verses[:limit], "truncated": len(verses) > limit, "link": passage_link(ref)}
            )
    return blocks


def passage_link(ref: Ref) -> str:
    """Where to read the passage elsewhere (the tool's bible.link setting), or "" for none."""
    pattern = site()["bible"].get("link", {}).get("url", "")
    return pattern.replace("{ref}", ref.label.replace(" ", "+")) if pattern else ""


def themed_css(css: str, branding: dict) -> str:
    """style.css with the colours, fonts and style settings from church.toml put into its two
    :root blocks (the first for light mode, the one inside prefers-color-scheme: dark for
    dark mode). A dark-mode value for a variable that only the first block lists is added
    to the dark block."""
    fonts = {"display": branding["fonts"].get("display"), "sans": branding["fonts"].get("body")}
    style = style_variables(branding.get("style", {}))
    light = {k: v for k, v in {**branding["colors"], **fonts, **style}.items() if k != "dark" and v}
    dark = branding["colors"]["dark"]

    def block_at(which: str) -> tuple[int, int]:
        start = css.find(":root {")
        if which == "dark":
            media = css.find("@media (prefers-color-scheme: dark)")
            start = css.find(":root {", media) if media >= 0 else -1
        if start < 0:
            raise ConfigError("[branding] sets colours, but style.css has no matching :root block.")
        return start, css.index("}", start)

    known = css[slice(*block_at("light"))] if light or dark else ""
    for which, values in (("light", light), ("dark", dark)):
        if not values:
            continue
        start, end = block_at(which)  # found afresh: the first block's edits move the second
        block = css[start:end]
        for name, value in values.items():
            pattern = rf"(\n\s*--{re.escape(name)}:\s*)[^;]*;"
            block, found = re.subn(pattern, lambda m: f"{m.group(1)}{value};", block)
            if not found and which == "dark" and re.search(rf"\n\s*--{re.escape(name)}:", known):
                block = block.rstrip() + f"\n    --{name}: {value};\n  "
            elif not found:
                raise ConfigError(f"[branding] '{name}' is not a colour or style variable in style.css.")
        css = css[:start] + block + css[end:]
    return css


def copy_static() -> None:
    """static/ into dist/assets/, then the church's own assets over it, then the colours
    and fonts from church.toml into style.css."""
    branding = settings()["branding"]
    assets = DIST / "assets"
    shutil.copytree(HERE / "static", assets)
    if branding["assets"]:
        folder = ROOT / branding["assets"]
        if not folder.is_dir():
            raise ConfigError(f"[branding] assets folder {folder} not found.")
        # Notes and the church's own page templates may sit in the same folder; neither is served.
        skip = shutil.ignore_patterns("*.md", "templates")
        shutil.copytree(folder, assets, dirs_exist_ok=True, ignore=skip)
    shutil.copy(assets / "favicon.ico", DIST / "favicon.ico")  # browsers ask for /favicon.ico
    for key in ("logo", "stylesheet"):
        if branding[key] and not (assets / branding[key]).is_file():
            raise ConfigError(f"[branding] {key} {branding[key]!r} is not in the tool's static/ folder or the assets folder.")
    css = assets / "style.css"
    css.write_bytes(themed_css(css.read_bytes().decode("utf-8"), branding).encode("utf-8"))


PLACE_LABELS = {"youtube": "YouTube", "facebook": "Facebook", "vimeo": "Vimeo", "spotify": "Spotify"}


def players(record: dict, chosen: dict) -> list[dict]:
    """The ways the page can play a sermon: at most one audio and one video, the one the
    church prefers first. Each has the place's own offset, so a time in the transcript
    lands on the same words wherever it is played."""
    ways = records.playable(record)
    first = "youtube" if chosen["player"] == "video" else "audio"
    picked = []
    for kind in (first, "audio" if first == "youtube" else "youtube"):
        # Of two places of one kind, the one whose recording is the sermon itself (no
        # offset) is played before one that holds a longer recording, such as a stream.
        way = min((w for w in ways if w["kind"] == kind), key=lambda w: abs(w["offset"]), default=None)
        if way is None:
            continue
        entry = record["places"][way["place"]]
        label = PLACE_LABELS.get(way["place"], "YouTube" if kind == "youtube" else chosen["listen_label"] or "the podcast site")
        picked.append({**way, "link": entry.get("url", ""), "label": label})
    return picked if chosen["switch"] else picked[:1]


def load() -> list[dict]:
    """Every sermon that is ready for the website, newest first, with everything a page
    shows worked out from its record."""
    chosen = site()
    found = [r for r in records.every(include_hidden=False) if records.is_public(r)]
    sermons = sorted(found, key=records.sort_key, reverse=True)
    valid_topics = set(topics.names())
    synonyms = topics.synonyms()
    for s in sermons:
        s.setdefault("speaker", "")
        s.setdefault("passage", "")
        s["topical"] = bool(s.get("topical")) and not s["passage"]
        s["year"] = s["date"][:4]
        s["date_long"] = long_date(s["date"])
        d = date.fromisoformat(s["date"])
        s["date_short"] = f"{d:%b} {d.day}"
        s["players"] = players(s, chosen)
        s["blocks"] = blocks_for(s, chosen)
        # The names the page templates have always used, kept for a church's own templates.
        main = s["players"][0]
        s["youtube_id"] = main["id"] if main["kind"] == "youtube" else ""
        s["audio_url"] = main["url"] if main["kind"] == "audio" else ""
        s["link"] = main["link"]
        picture = s.get("picture") or {}
        s["image"] = f"%BASE%{picture['file']}" if picture.get("file") else picture.get("url", "")
        # A picture the church keeps with the sermon is what a shared link shows. A picture
        # that is only an address (a thumbnail, a podcast's art) leaves the site's own.
        s["image_url"] = f"{chosen['url'].rstrip('/')}/{picture['file']}" if picture.get("file") else ""
        transcript = records.read_transcript(s)
        s["duration"] = s.get("duration") or (s.get("recording") or {}).get("duration") or (transcript or {}).get("duration") or 0
        s["duration_text"] = clock(s["duration"]) if s["duration"] else ""
        # A sermon with no summary written from its transcript shows the church's own words.
        s["summary"] = s.get("summary") or s.get("description") or ""
        s["passage_refs"] = find_refs(s["passage"], strict=True)
        s["books"] = list(dict.fromkeys(r.book for r in s["passage_refs"]))
        s["topics"] = [t for t in s.get("topics") or [] if t in valid_topics]
        s["sections"] = [
            {**sec, "note": sec.get("note", ""), "minutes": max(1, round((sec["end"] - sec["start"]) / 60))}
            for sec in s.get("sections") or []
            if sec["topic"] in valid_topics and sec["topic"] not in s["topics"]
        ]
        s["topic_synonyms"] = []
        s["paragraphs"], s["mentions"], s["reading_count"] = [], [], 0
        s["before"], s["after"], s["sermon_start"] = [], [], 0
        # Where the sermon sits in a recording of a whole service.
        bounds = s.get("bounds")
        if bounds and not 0 <= bounds.get("start", -1) < bounds.get("end", 0):
            bounds = None
        s["passage_text"] = passage_text(s["passage_refs"])
        s["passage_verses"] = sum(len(b["verses"]) for b in s["passage_text"])
        if transcript:
            segments = transcript["segments"]
            spoken = transcript_refs(segments)
            readings = find_readings(segments, s["passage_refs"] + [r for r, _ in spoken], tuple(chosen["bible"]["match"]))
            s["reading_count"] = len(readings)
            s["paragraphs"] = paragraphs(segments)
            if bounds:
                # Only the sermon is searched, indexed and shown; the rest is folded away.
                s["before"] = [p for p in s["paragraphs"] if p["t"] < bounds["start"]]
                s["after"] = [p for p in s["paragraphs"] if p["t"] >= bounds["end"]]
                s["paragraphs"] = [p for p in s["paragraphs"] if bounds["start"] <= p["t"] < bounds["end"]]
                spoken = [(ref, t) for ref, t in spoken if bounds["start"] <= t < bounds["end"]]
                s["sections"] = [sec for sec in s["sections"] if bounds["start"] <= sec["start"] < bounds["end"]]
                s["sermon_start"] = bounds["start"]
                s["service_text"], s["duration"] = s["duration_text"], bounds["end"] - bounds["start"]
                s["duration_text"] = clock(s["duration"])
            s["topic_synonyms"] = [w for t in s["topics"] for w in synonyms.get(t, [])]
            starts = {sec["start"]: sec for sec in s["sections"]}
            for p in s["before"] + s["paragraphs"] + s["after"]:
                p["section"] = starts.get(p["t"])
                p["html"] = paragraph_html(p["segs"], segments, readings)
            # Collapse repeats: one entry per distinct reference, first time it's heard.
            seen: dict[str, dict] = {}
            for ref, t in spoken:
                entry = seen.setdefault(ref.label, {"ref": ref, "t": t, "count": 0})
                entry["count"] += 1
            s["mentions"] = sorted(seen.values(), key=lambda m: m["ref"].sort_key)
        s["has_transcript"] = bool(s["paragraphs"])
    return sermons


def scripture_index(sermons: list[dict]) -> dict:
    """book -> {'whole': [...], 'chapters': {n: {'primary': [...], 'mentions': [...]}}}"""
    index = {
        b: {"whole": [], "chapters": defaultdict(lambda: {"primary": [], "mentions": []})}
        for b in BOOK_NAMES
    }
    for s in sermons:
        primary_chapters = set()
        for ref in s["passage_refs"]:
            if ref.chapter is None:
                index[ref.book]["whole"].append({"sermon": s, "ref": ref})
            for ch in ref.chapters:
                primary_chapters.add((ref.book, ch))
                index[ref.book]["chapters"][ch]["primary"].append({"sermon": s, "ref": ref})
        by_chapter: dict[tuple, list] = defaultdict(list)
        for m in s["mentions"]:
            for ch in m["ref"].chapters:
                if (m["ref"].book, ch) not in primary_chapters:
                    by_chapter[(m["ref"].book, ch)].append(m)
        for (book, ch), mentions in by_chapter.items():
            index[book]["chapters"][ch]["mentions"].append(
                {"sermon": s, "items": mentions, "t": min(m["t"] for m in mentions)}
            )
    for book in index.values():
        for ch in book["chapters"].values():
            ch["primary"].sort(key=lambda e: (e["ref"].verse or 0, e["sermon"]["date"]))
            ch["mentions"].sort(key=lambda e: e["sermon"]["date"], reverse=True)
    return index


def chapter_refs(entry: dict) -> dict:
    """One book's references in the compact form search uses: for each chapter, the sermons
    preached from it and the ones that mention it, each with the verses covered in that
    chapter ([first, last]; the whole chapter is [1, 999])."""

    def span(ref: Ref, chapter: int) -> list[int]:
        if ref.verse is None:
            return [1, 999]
        last_chapter = ref.end_chapter or ref.chapter
        lo = ref.verse if ref.chapter == chapter else 1
        hi = (ref.end_verse or ref.verse) if last_chapter == chapter else 999
        return [lo, hi]

    def who(s: dict) -> dict:
        return {"id": s["id"], "title": s["title"], "date": s["date_long"], "speaker": s["speaker"]}

    out = {}
    for n, ch in entry["chapters"].items():
        out[n] = {
            "preached": [{**who(e["sermon"]), "label": e["ref"].label, "v": span(e["ref"], n)} for e in ch["primary"]],
            "mentioned": [
                {**who(e["sermon"]), "label": m["ref"].label, "v": span(m["ref"], n), "t": m["t"]}
                for e in ch["mentions"]
                for m in e["items"]
                if n in m["ref"].chapters
            ],
        }
    return out


def template_loader():
    """The built-in templates, with the church's own ([branding] templates) looked in first.
    A file there with the same name as a built-in one replaces it."""
    folder = settings()["branding"]["templates"]
    if not folder:
        return FileSystemLoader(HERE / "templates")
    if not (ROOT / folder).is_dir():
        raise ConfigError(f"[branding] templates folder {ROOT / folder} not found.")
    return ChoiceLoader([FileSystemLoader(ROOT / folder), FileSystemLoader(HERE / "templates")])


def build(base: str = "/", run_pagefind: bool = True) -> None:
    base = "/" + base.strip("/") + "/" if base.strip("/") else "/"
    env = Environment(
        loader=template_loader(),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["clock"] = clock
    env.filters["bookslug"] = slug
    env.filters["topicslug"] = topics.topic_slug
    chosen = site()
    sermons = load()
    if not sermons:
        raise SystemExit(
            "No sermon is ready for the website yet. A sermon is shown once it has a title, a date and "
            "somewhere to play. `uv run kit next` says what each one is waiting for."
        )
    # What the page templates see as `cfg`: the church, its look, and this tool's settings.
    # `source` holds the "listen on" link under the name templates have always used.
    listen = {"listen_label": chosen["listen_label"], "listen_url": chosen["listen_url"]}
    cfg = {**settings(), "site": chosen, "bible": chosen["bible"], "source": listen}
    cfg["bible"].setdefault("link", {"label": "", "url": "", "note": ""})
    site_url = chosen["url"].rstrip("/")
    watched = sum(s["players"][0]["kind"] == "youtube" for s in sermons)
    env.globals.update(
        base=base,
        cfg=cfg,
        site_title=chosen["title"],
        church_name=cfg["church"]["name"],
        site_url=site_url,
        # Most sermons are watched rather than listened to: changes a few words on the site.
        video=watched * 2 > len(sermons),
    )

    # Empty dist/ rather than deleting it, so a preview server running in it keeps working.
    DIST.mkdir(exist_ok=True)
    for child in DIST.iterdir():
        shutil.rmtree(child) if child.is_dir() else child.unlink()
    copy_static()
    # Each sermon's own picture, where the church keeps one with its data.
    for s in sermons:
        picture = (s.get("picture") or {}).get("file")
        if picture and (DATA / picture).exists():
            (DIST / "pictures").mkdir(exist_ok=True)
            shutil.copy(DATA / picture, DIST / picture)

    def render(template: str, out: str, **ctx) -> None:
        path = DIST / out
        path.parent.mkdir(parents=True, exist_ok=True)
        ctx["page_url"] = f"{site_url}/{out.removesuffix('index.html')}"
        html = env.get_template(template).render(**ctx).replace("%BASE%", base)
        path.write_text(html, encoding="utf-8")

    index = scripture_index(sermons)
    transcribed = sum(s["has_transcript"] for s in sermons)

    speakers: dict[str, list] = defaultdict(list)
    years: dict[str, list] = defaultdict(list)
    for s in sermons:
        years[s["year"]].append(s)
        if s["speaker"]:
            speakers[s["speaker"]].append(s)
    speaker_list = sorted(speakers.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    env.globals["first_year"] = min(years)
    # With one preacher (or none named) a Speakers page says nothing: leave it out.
    show_speakers = len(speakers) > 1
    env.globals["show_speakers"] = show_speakers

    by_topic: dict[str, list] = defaultdict(list)
    for s in sermons:
        for t in s["topics"]:
            by_topic[t].append(s)
    parts: dict[str, list] = defaultdict(list)
    for s in sermons:
        for sec in s["sections"]:
            parts[sec["topic"]].append({"sermon": s, **sec})
    groups = [
        {
            "name": g["group"],
            "topics": [
                {
                    "name": t["name"],
                    "about": t.get("about", ""),
                    "synonyms": t.get("synonyms", []),
                    "slug": topics.topic_slug(t["name"]),
                    "sermons": by_topic[t["name"]],
                    "parts": parts[t["name"]],
                }
                for t in g["topics"]
                if by_topic[t["name"]] or parts[t["name"]]
            ],
        }
        for g in topics.groups()
    ]
    groups = [g for g in groups if g["topics"]]

    book_stats = []
    for name in BOOK_NAMES:
        entry = index[name]
        preached = {e["sermon"]["id"] for c in entry["chapters"].values() for e in c["primary"]}
        preached |= {e["sermon"]["id"] for e in entry["whole"]}
        mentioned = {e["sermon"]["id"] for c in entry["chapters"].values() for e in c["mentions"]}
        book_stats.append(
            {
                "name": name,
                "testament": TESTAMENT[name],
                "preached": len(preached),
                "mentioned": len(mentioned - preached),
            }
        )

    render(
        "index.html",
        "index.html",
        recent=sermons[:12],
        total=len(sermons),
        transcribed=transcribed,
        first_year=min(years),
        book_aliases={alias.lower(): [name, slug(name)] for alias, name in book_aliases().items()},
        topic_index=[
            {
                "name": t["name"],
                "about": t["about"],
                "synonyms": t["synonyms"],
                "url": f"topics/{t['slug']}/",
                "sermons": len(t["sermons"]),
                "sections": len(t["parts"]),
            }
            for g in groups
            for t in g["topics"]
        ],
    )
    render("all.html", "all/index.html", years=sorted(years.items(), reverse=True), total=len(sermons))
    if show_speakers:
        render("speakers.html", "speakers/index.html", speakers=speaker_list)
    render("scripture.html", "scripture/index.html", books=book_stats)
    render(
        "topics.html",
        "topics/index.html",
        groups=groups,
        tagged=sum(bool(s["topics"]) for s in sermons),
        total=len(sermons),
    )
    for g in groups:
        for t in g["topics"]:
            render("topic.html", f"topics/{t['slug']}/index.html", t=t, group=g["name"])
    for i, s in enumerate(sermons):
        render(
            "sermon.html",
            f"sermon/{s['id']}/index.html",
            s=s,
            newer=sermons[i - 1] if i else None,
            older=sermons[i + 1] if i + 1 < len(sermons) else None,
        )
    for name in BOOK_NAMES:
        entry = index[name]
        chapters = [
            {"n": n, **entry["chapters"][n]}
            for n in range(1, CHAPTERS[name] + 1)
            if n in entry["chapters"]
        ]
        render(
            "book.html",
            f"scripture/{slug(name)}/index.html",
            book=name,
            whole=entry["whole"],
            chapters=chapters,
            chapter_word="Psalm" if name == "Psalms" else "Chapter",
        )
    # One file per book of who preached from or mentioned each chapter, fetched when someone
    # searches for a reference like "Matthew 12" or "John 1:23".
    for name in BOOK_NAMES:
        path = DIST / "refs" / f"{slug(name)}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(chapter_refs(index[name]), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # One small file per chapter, fetched when a reader opens a passage.
    for name, chapters in bible(chosen["bible"]["display"]).items():
        folder = DIST / "bible" / slug(name)
        folder.mkdir(parents=True, exist_ok=True)
        for n, verses in enumerate(chapters, 1):
            (folder / f"{n}.json").write_text(
                json.dumps(verses, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
            )
    # The newest sermon, for the church website's "Latest sermon" card.
    newest = sermons[0]
    latest = {
        "id": newest["id"],
        "title": newest["title"],
        "date": newest["date_long"],
        "speaker": newest["speaker"],
        "passage": newest["passage"],
        "minutes": round(newest["duration"] / 60) if newest["duration"] else None,
        "summary": newest.get("summary", ""),
        "topics": newest["topics"],
        "url": f"{site_url}/sermon/{newest['id']}/",
        "count": len(sermons),
    }
    (DIST / "latest.json").write_text(json.dumps(latest, ensure_ascii=False), encoding="utf-8")
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    print(f"built {len(sermons)} sermon pages ({transcribed} with transcripts) -> {DIST}")

    if run_pagefind:
        subprocess.run(
            [sys.executable, "-m", "pagefind", "--site", str(DIST)], check=True
        )

