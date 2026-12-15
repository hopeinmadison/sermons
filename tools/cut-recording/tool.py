"""Trim a recording to the sermon and move every time that was measured on the longer one."""

from __future__ import annotations

from pathlib import Path

from kit import media


def shifted(transcript: dict, start: float, end: float) -> dict:
    """The sentences that begin inside [start, end), with their times counted from start."""
    kept = [[round(max(s[0] - start, 0), 2), round(min(s[1], end) - start, 2), s[2]]
            for s in transcript["segments"] if start <= s[0] < end]
    return {"model": transcript["model"], "duration": round(end - start, 2), "segments": kept}


def run(job) -> dict:
    recording, bounds = job.needs["recording"], job.needs["bounds"]
    source = Path(recording["file"])
    length = recording.get("duration") or media.probe(source)["duration"]
    start = max(bounds["start"] - float(job.settings["lead_in"]), 0)
    end = min(bounds["end"] + float(job.settings["lead_out"]), length) if length else bounds["end"] + float(job.settings["lead_out"])
    if end - start < 60:
        raise SystemExit(f"The sermon's bounds leave only {end - start:.0f} seconds. Nothing was cut.")
    target = job.work / f"sermon{source.suffix.lower()}"
    if target.resolve() == source.resolve():
        target = job.work / f"sermon-cut{source.suffix.lower()}"
    if job.settings["copy"]:
        codecs = ["-c", "copy"]
    elif recording["kind"] == "video":
        codecs = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
    else:
        codecs = []  # ffmpeg picks the usual codec for the kind of file
    media.ffmpeg("-ss", f"{start:.2f}", "-i", source, "-t", f"{end - start:.2f}", *codecs, target)
    info = media.probe(target)
    # A copied video starts at the key frame before the cut, so it runs a little long at the front.
    early = max(info["duration"] - (end - start), 0) if job.settings["copy"] and recording["kind"] == "video" else 0
    start -= early
    out: dict = {
        "recording": {"file": str(target), "original": recording.get("original") or source.name, "kind": info["kind"], "duration": info["duration"]},
        "bounds": None,  # the recording is the sermon now
    }
    if transcript := job.needs.get("transcript"):
        out["transcript"] = shifted(transcript, start, end)
        if not out["transcript"]["segments"]:
            raise SystemExit("No sentence of the transcript falls inside the sermon's bounds. Nothing was cut.")
    if sections := job.needs.get("sections"):
        out["sections"] = [{**s, "start": round(s["start"] - start, 2), "end": round(min(s["end"], end) - start, 2)}
                           for s in sections if start <= s["start"] < end]
    if places := job.needs.get("places"):
        # Those places still hold the longer recording: a time in the sermon is that much later there.
        out["places"] = {name: {"offset": round(entry.get("offset", 0) + start, 2)} for name, entry in places.items()}
    job.log(f"cut to {info['duration'] / 60:.1f} minutes, starting {start / 60:.1f} minutes into the recording")
    return out
