"""Begin sermons from a podcast feed."""

from __future__ import annotations

import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from kit.details import https, parse_description, since_day
from kit.media import AGENT

ITUNES = "{http://www.itunes.com/dtds/podcast-1.0.dtd}"


def _duration(value: str | None) -> int:
    if not value:
        return 0
    seconds = 0
    for part in value.split(":"):
        seconds = seconds * 60 + int(float(part))
    return seconds


def fetch_feed(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(request, timeout=60) as resp:
        return resp.read()


def parse_feed(xml: bytes, timezone: str, place: str = "podcast", speaker: str = "") -> list[dict]:
    """Each episode of a feed as {"pieces": ..., "match": ...}, the way a tool that
    begins sermons hands them to the kit."""
    channel = ET.fromstring(xml).find("channel")
    tz = ZoneInfo(timezone)
    found = []
    for item in channel.iter("item"):
        enclosure = item.find("enclosure")
        if enclosure is None or not enclosure.get("url"):
            continue
        published = parsedate_to_datetime(item.findtext("pubDate"))
        image = item.find(f"{ITUNES}image")
        guid = (item.findtext("guid") or enclosure.get("url")).strip()
        described = parse_description(item.findtext("description") or "")
        entry = {"id": guid, "audio": https(enclosure.get("url")), "at": published.isoformat()}
        if link := https(item.findtext("link") or ""):
            entry["url"] = link
        if size := int(enclosure.get("length") or 0):
            entry["bytes"] = size
        picture = https(image.get("href")) if image is not None and image.get("href") else ""
        found.append({
            "match": {"place": place, "id": guid},
            "pieces": {
                "title": (item.findtext("title") or "").strip(),
                "date": published.astimezone(tz).date().isoformat(),
                "published": published.isoformat(),
                "speaker": described["speaker"] or speaker,
                "passage": described["passage"],
                "description": described["description"],
                "duration": _duration(item.findtext(f"{ITUNES}duration")),
                "picture": {"url": picture} if picture.startswith("https://") else None,
                "places": {place: entry},
            },
        })
    return found


def start(job) -> list[dict]:
    settings, args = job.settings, job.args
    place = settings["place"]
    xml = Path(args["feed_file"]).read_bytes() if args.get("feed_file") else fetch_feed(settings["feed"])
    found = parse_feed(xml, job.church["church"]["timezone"], place, settings["speaker"])
    known = {(r.get("places") or {}).get(place, {}).get("id") for r in job.records}
    if since := since_day(settings["since"], "config/import-podcast.toml"):
        # What is already recorded is still refreshed; nothing older is begun.
        early = [f for f in found if f["match"]["id"] not in known and f["pieces"]["date"] < since]
        found = [f for f in found if f not in early]
        if early:
            job.log(f"{len(early)} left out: posted before {since}")
    limit = args.get("limit")
    if limit is not None:
        # Keep what is already recorded, and only the newest `limit` of the rest.
        new = sorted((f for f in found if f["match"]["id"] not in known), key=lambda f: f["pieces"]["published"], reverse=True)
        keep = {f["match"]["id"] for f in new[: int(limit)]}
        found = [f for f in found if f["match"]["id"] in known or f["match"]["id"] in keep]
    # Oldest first, so two sermons with one title get the same ids on every run.
    return sorted(found, key=lambda f: f["pieces"]["published"])
