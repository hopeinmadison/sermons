"""Transcribe a sermon's recording with Whisper."""

from __future__ import annotations

import time

from . import whisper

_loaded: dict[tuple, whisper.Whisper] = {}


def hint(job) -> str:
    """What the recogniser is told to expect: the church, the town, how Scripture is
    cited, and what is already known about this sermon."""
    church = job.church["church"]
    place = f" in {church['location']}" if church.get("location") else ""
    text = f"A sermon from {church['name']}{place}. Turn in your Bibles to Romans 8:28, 1 Corinthians 13:4-7, and Psalm 23."
    known = [str(job.needs[k]) for k in ("title", "speaker", "passage") if job.needs.get(k)]
    if known:
        text += " " + ". ".join(known) + "."
    if job.settings["hint"]:
        text += " " + job.settings["hint"]
    return text


def run(job) -> dict:
    settings = job.settings
    key = (settings["model"], settings["device"], settings["batch_size"])
    if key not in _loaded:  # kept between sermons: loading the model takes longer than a short sermon
        _loaded[key] = whisper.Whisper(settings["model"], device=settings["device"], batch_size=settings["batch_size"] or None)
    started = time.time()
    result = _loaded[key].transcribe(job.needs["recording"]["file"], prompt=hint(job), language=settings["language"])
    if not result["segments"]:
        raise SystemExit("No speech was found in the recording.")
    wall = max(time.time() - started, 0.001)
    job.log(f"{result['duration'] / 60:.0f} minutes of sound in {wall:.0f}s ({result['duration'] / wall:.0f}x), {len(result['segments'])} sentences")
    return {"transcript": {"model": settings["model"], **result}}
