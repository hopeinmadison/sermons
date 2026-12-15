"""Save one frame of a sermon's video as its picture."""

from __future__ import annotations

from kit import media


def run(job) -> dict:
    recording = job.needs["recording"]
    if recording["kind"] != "video":
        raise SystemExit("This sermon's recording is audio only, so there is no frame to grab.")
    at = min(float(job.settings["at"]), max((recording.get("duration") or 0) - 1, 0))
    frame = job.folder / "frame.jpg"
    media.ffmpeg("-ss", f"{at:.2f}", "-i", recording["file"], "-frames:v", "1", "-q:v", "2", frame)
    if not frame.exists():
        raise SystemExit(f"No frame could be read {at:.0f} seconds into the video.")
    return {"picture": {"file": str(frame)}}
