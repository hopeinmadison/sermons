"""Bring a recording's loudness to a standard level (two-pass EBU R128 with ffmpeg's loudnorm)."""

from __future__ import annotations

import json
import re
from pathlib import Path

from kit import media

_SOUND = {".mp3": ["-c:a", "libmp3lame"], ".m4a": ["-c:a", "aac"], ".mp4": ["-c:a", "aac"], ".mov": ["-c:a", "aac"],
          ".m4v": ["-c:a", "aac"], ".mkv": ["-c:a", "aac"], ".aac": ["-c:a", "aac"], ".ogg": ["-c:a", "libvorbis"],
          ".webm": ["-c:a", "libopus"], ".opus": ["-c:a", "libopus"]}


def measured(printed: str) -> dict:
    """The measurements loudnorm prints as JSON at the end of what ffmpeg says."""
    blocks = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", printed)
    if not blocks:
        raise media.MediaError("ffmpeg did not report the loudness it measured.")
    return json.loads(blocks[-1])


def run(job) -> dict:
    recording, settings = job.needs["recording"], job.settings
    source = Path(recording["file"])
    aim = f"I={settings['target']}:TP={settings['peak']}:LRA={settings['range']}"
    first = measured(media.ffmpeg("-i", source, "-vn", "-af", f"loudnorm={aim}:print_format=json", "-f", "null", "-"))
    if first["input_i"] in ("-inf", "inf"):
        raise SystemExit("The recording is silent, so there is nothing to level.")
    ending = source.suffix.lower()
    if ending not in _SOUND and recording["kind"] == "audio" and ending not in (".wav", ".flac"):
        ending = ".m4a"  # a kind ffmpeg may not write; AAC plays everywhere
    target = job.work / f"leveled{ending}"
    # Levelled before: the file to write is the file being read, so write beside it first.
    written = target.with_name(f"leveling{ending}") if target.resolve() == source.resolve() else target
    correct = (f"loudnorm={aim}:measured_I={first['input_i']}:measured_TP={first['input_tp']}:measured_LRA={first['input_lra']}"
               f":measured_thresh={first['input_thresh']}:offset={first['target_offset']}:linear=true:print_format=json")
    sound = [*_SOUND.get(ending, []), *(["-b:a", settings["bitrate"]] if ending in _SOUND else [])]
    picture = ["-c:v", "copy"] if recording["kind"] == "video" else ["-vn"]
    second = measured(media.ffmpeg("-i", source, "-af", correct, "-ar", "48000", *picture, *sound,
                                   *(["-movflags", "+faststart"] if ending in (".mp4", ".m4a", ".mov", ".m4v") else []), written))
    if written != target:
        written.replace(target)
    info = media.probe(target)
    loudness = round(float(second["output_i"]), 1)
    job.log(f"was {float(first['input_i']):.1f} LUFS, now {loudness} LUFS")
    return {
        "loudness": loudness,
        "recording": {"file": str(target), "original": recording.get("original") or source.name, "kind": info["kind"], "duration": info["duration"]},
    }
