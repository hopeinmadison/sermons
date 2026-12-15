"""Download a sermon's recording from a place it is posted."""

from __future__ import annotations

from pathlib import Path
from urllib.parse import urlparse

from kit import media, records


def _from_youtube(way: dict, want: str, height: int, folder: Path) -> Path:
    try:
        import yt_dlp
    except ImportError:
        raise SystemExit("This sermon plays on YouTube. Fetching from YouTube needs yt-dlp: run `uv sync --extra youtube`.") from None
    wanted = f"bv*[height<={height}]+ba/b[height<={height}]/b" if want == "video" else "bestaudio/best"
    options = {"format": wanted, "outtmpl": str(folder / "recording.%(ext)s"), "retries": 3, "quiet": True,
               "noprogress": True, "overwrites": True}
    if want == "video":
        options["merge_output_format"] = "mp4"
    with yt_dlp.YoutubeDL(options) as reader:
        info = reader.extract_info(way["url"], download=True)
        downloads = info.get("requested_downloads") or [{}]
        return Path(downloads[0].get("filepath") or reader.prepare_filename(info))


def run(job) -> dict:
    want, place = job.settings["want"], job.settings["place"]
    ways = [w for w in records.playable(job.record) if not place or w["place"] == place]
    if not ways:
        raise SystemExit(f"This sermon has nowhere to fetch from{f' called {place!r}' if place else ''}.")
    ways.sort(key=lambda w: w["kind"] != ("youtube" if want == "video" else "audio"))
    way = ways[0]
    if way["kind"] == "youtube":
        file = _from_youtube(way, want, job.settings["height"], job.work)
    else:
        if want == "video":
            job.log(f"only audio is posted at {way['place']}; fetching that")
        ending = Path(urlparse(way["url"]).path).suffix.lower()
        file = job.work / f"recording{ending if 2 <= len(ending) <= 5 else '.mp3'}"
        media.download(way["url"], file)
    info = media.probe(file)
    job.log(f"fetched {file.name} from {way['place']}: {info['kind']}, {info['duration'] / 60:.0f} minutes")
    return {"recording": {"file": str(file), "original": file.name, "kind": info["kind"], "duration": info["duration"]}}
