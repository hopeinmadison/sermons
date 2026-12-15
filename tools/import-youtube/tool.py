"""Begin sermons from a YouTube playlist, read with yt-dlp.

The playlist is listed in one cheap request. Then the details of each video that has no
record yet are asked for, with a short pause between requests. Videos that are private,
deleted, members-only, upcoming or still live are skipped and tried again on the next
run.

YouTube blocks per-video requests from datacenter addresses such as GitHub Actions:
listing the playlist works there, but video details and downloads do not. Run this on a
home or office connection.
"""

from __future__ import annotations

import json
import re
import sys
import time
from collections import Counter
from datetime import datetime, timezone as dt_timezone
from urllib.parse import parse_qs, urlparse
from zoneinfo import ZoneInfo

from kit.bible import find_refs
from kit.details import parse_description, since_day

_PLAYLIST_ID = re.compile(r"^[A-Za-z0-9_-]{10,}$")
_GONE_TITLES = {"[Private video]", "[Deleted video]", "[Unavailable video]"}


def playlist_id(value: str) -> str:
    """The id from a playlist id or a playlist URL, or "" if it is neither."""
    value = (value or "").strip()
    if "/" in value or "list=" in value:
        url = value if "://" in value else f"https://{value}"
        value = parse_qs(urlparse(url).query).get("list", [""])[0]
    return value if _PLAYLIST_ID.match(value) else ""


def watch_url(video_id: str) -> str:
    return f"https://www.youtube.com/watch?v={video_id}"


def skip_reason(info: dict) -> str:
    """Why a video (a playlist entry or its full details) can't be used yet, or "" if it can."""
    if not info.get("title") or info["title"] in _GONE_TITLES:
        return "unavailable"
    availability = info.get("availability")
    if availability == "private":
        return "private"
    if availability in ("premium_only", "subscriber_only"):
        return "members-only"
    if availability == "needs_auth":
        return "sign-in required"
    live = info.get("live_status")
    if live == "is_upcoming":
        return "upcoming"
    if live in ("is_live", "post_live"):
        return "live"
    return ""


def error_reason(message: str) -> str:
    """Sort a yt-dlp error into a skip reason. "blocked" means YouTube refused this address
    (a bot check or rate limit), so asking about more videos now is pointless."""
    m = message.lower()
    if "not a bot" in m or "sign in to confirm" in m or "try again later" in m or "429" in m:
        return "blocked"
    if "member" in m:
        return "members-only"
    if "private" in m:
        return "private"
    if "premiere" in m or "live event" in m or "will begin" in m or "scheduled" in m:
        return "upcoming"
    if "unavailable" in m or "removed" in m or "terminated" in m or "deleted" in m:
        return "unavailable"
    return "error"


def first_line(exc: BaseException) -> str:
    text = str(exc).strip()
    return text.splitlines()[0].removeprefix("ERROR: ") if text else repr(exc)


def found(info: dict, timezone: str, speaker: str = "", place: str = "youtube") -> dict:
    """One video's details from yt-dlp as {"pieces": ..., "match": ...}."""
    video_id = info["id"]
    title = info["title"].strip()
    stamp = info.get("release_timestamp") or info.get("timestamp")
    tz = ZoneInfo(timezone)
    if stamp:
        published = datetime.fromtimestamp(stamp, dt_timezone.utc)
        day = published.astimezone(tz).date()
    else:  # only a date (YYYYMMDD); take it as midnight in the church's time zone
        day = datetime.strptime(info["upload_date"], "%Y%m%d").date()
        published = datetime(day.year, day.month, day.day, tzinfo=tz).astimezone(dt_timezone.utc)
    described = parse_description(info.get("description") or "")
    passage = "; ".join(r.label for r in find_refs(title, strict=True)) or described["passage"]
    return {
        "match": {"place": place, "id": video_id},
        "pieces": {
            "title": title,
            "date": day.isoformat(),
            "published": published.isoformat(),
            "speaker": described["speaker"] or speaker,
            "passage": passage,
            # A YouTube description is not the church's words about the sermon (links,
            # chapters, promotion), so it is not kept.
            "duration": int(info.get("duration") or 0),
            "picture": {"url": f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"},
            "places": {place: {"id": video_id, "url": watch_url(video_id), "at": published.isoformat()}},
        },
    }


class _Log:
    """yt-dlp's messages: warnings are shown, errors are raised and reported by the caller."""

    def debug(self, msg: str) -> None:
        pass

    info = debug
    error = debug

    def warning(self, msg: str) -> None:
        print(f"yt-dlp: {msg.removeprefix('WARNING: ')}", file=sys.stderr, flush=True)


def ydl(**options):
    import yt_dlp

    return yt_dlp.YoutubeDL({"quiet": True, "noprogress": True, "logger": _Log(), **options})


def listing(playlist: str) -> list[dict]:
    """The playlist's entries, without per-video requests."""
    with ydl(extract_flat="in_playlist") as reader:
        info = reader.extract_info(f"https://www.youtube.com/playlist?list={playlist}", download=False)
    return [e for e in info.get("entries") or [] if e and e.get("id")]


def details(video_id: str) -> dict:
    with ydl(skip_download=True) as reader:
        return reader.extract_info(watch_url(video_id), download=False)


def start(job) -> list[dict]:
    """A record for each video of the playlist that has none yet. Videos already recorded
    cost no request and are left as they are."""
    from yt_dlp.utils import DownloadError

    settings = job.settings
    place, playlist = settings["place"], playlist_id(settings["playlist"])
    if not playlist:
        raise SystemExit(f"config/import-youtube.toml: 'playlist' is {settings['playlist']!r}, which is not a playlist address or id.")
    known = {(r.get("places") or {}).get(place, {}).get("id") for r in job.records}
    since = since_day(settings["since"], "config/import-youtube.toml")
    # A video's day is only known once it has been asked about. The ones found to be
    # from before 'since' are noted on this machine, so each is asked about only once.
    note = job.folder / "before-since.json"
    early: set[str] = set()
    if since and note.exists():
        kept = json.loads(note.read_text(encoding="utf-8"))
        early = set(kept["ids"]) if kept.get("since") == since else set()
    entries = listing(playlist)
    out, todo, skipped = [], [], Counter()
    for entry in entries:
        if entry["id"] in known:
            continue
        if entry["id"] in early:
            skipped[f"posted before {since}"] += 1
        elif reason := skip_reason(entry):
            skipped[reason] += 1
        else:
            todo.append(entry["id"])
    limit = job.args.get("limit")
    held = max(len(todo) - int(limit), 0) if limit is not None else 0
    todo = todo[: len(todo) - held]
    left = 0
    for n, video_id in enumerate(todo):
        if n:
            time.sleep(settings["pause"])
        try:
            info = details(video_id)
        except DownloadError as exc:
            if error_reason(str(exc)) == "blocked":
                left = len(todo) - n
                job.log(f"stopped: YouTube refused a request ({first_line(exc)}). {left} new videos are left "
                        "for the next run. This needs a home connection.")
                break
            skipped[error_reason(str(exc))] += 1
            continue
        if reason := skip_reason(info):
            skipped[reason] += 1
            continue
        item = found(info, job.church["church"]["timezone"], settings["speaker"], place)
        if since and item["pieces"]["date"] < since:
            early.add(video_id)
            skipped[f"posted before {since}"] += 1
            continue
        out.append(item)
    if since:
        note.write_text(json.dumps({"since": since, "ids": sorted(early)}), encoding="utf-8")
    why = ", ".join(f"{count} {reason}" for reason, count in skipped.most_common())
    job.log(
        f"{len(entries)} in the playlist: {len(known & {e['id'] for e in entries})} known, {len(out)} new, "
        f"{sum(skipped.values())} skipped{f' ({why})' if why else ''}"
        f"{f', {left} not fetched yet' if left else ''}{f', {held} left for later (limit)' if held else ''}"
    )
    return sorted(out, key=lambda f: f["pieces"]["published"])
