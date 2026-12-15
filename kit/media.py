"""Helpers for tools that handle recordings: looking at a file, running ffmpeg, and
downloading."""

from __future__ import annotations

import json
import shutil
import subprocess
import time
import urllib.request
from pathlib import Path

AGENT = "sermon-kit/1.0"


class MediaError(RuntimeError):
    pass


def need(program: str) -> str:
    found = shutil.which(program)
    if not found:
        raise MediaError(f"{program} is not installed on this machine. Install ffmpeg (ffmpeg.org) and try again.")
    return found


def probe(path: Path) -> dict:
    """What a media file is: {"kind": "audio" | "video", "duration": seconds, "width",
    "height"}. A picture attached to an audio file (cover art) does not make it a video."""
    done = subprocess.run(
        [need("ffprobe"), "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if done.returncode != 0:
        raise MediaError(f"{path.name} cannot be read as audio or video: {done.stderr.strip()[-300:]}")
    info = json.loads(done.stdout)
    streams = info.get("streams", [])
    video = [s for s in streams if s.get("codec_type") == "video" and not s.get("disposition", {}).get("attached_pic")]
    if not video and not any(s.get("codec_type") == "audio" for s in streams):
        raise MediaError(f"{path.name} has no audio or video in it.")
    out = {"kind": "video" if video else "audio", "duration": round(float(info.get("format", {}).get("duration") or 0), 2)}
    if video:
        out.update(width=video[0].get("width"), height=video[0].get("height"))
    return out


def ffmpeg(*args: str) -> str:
    """Run ffmpeg, replacing any file it is told to write. Returns what it printed, which
    some filters report their measurements in."""
    done = subprocess.run(
        [need("ffmpeg"), "-hide_banner", "-nostdin", "-y", *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if done.returncode != 0:
        raise MediaError(f"ffmpeg failed: {done.stderr.strip()[-600:]}")
    return done.stderr


def download(url: str, dest: Path) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=120) as resp, open(dest, "wb") as out:
                while chunk := resp.read(1 << 20):
                    out.write(chunk)
            return
        except OSError:
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))


def fetch(url: str, limit: int = 8_000_000) -> tuple[str, bytes]:
    """A small file from the web as (mime type, bytes)."""
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=60) as resp:
        return resp.headers.get_content_type(), resp.read(limit)


def picture(value: dict | None) -> tuple[str, bytes] | None:
    """A sermon's picture as (mime type, bytes) for something that will look at it, or
    None when it cannot be had. `value` is the picture piece: {"file"} or {"url"}. For a
    YouTube thumbnail the large one is tried first, since it reads better."""
    if not value:
        return None
    if value.get("file"):
        path = Path(value["file"])
        kinds = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
        return (kinds[path.suffix.lower()], path.read_bytes()) if path.exists() and path.suffix.lower() in kinds else None
    urls = [value.get("url", "")]
    if "i.ytimg.com/vi/" in urls[0]:
        urls.insert(0, urls[0].rsplit("/", 1)[0] + "/maxresdefault.jpg")
    for url in filter(None, urls):
        try:
            mime, data = fetch(url)
        except OSError:
            continue
        if mime in ("image/jpeg", "image/png", "image/webp"):
            return mime, data
    return None
