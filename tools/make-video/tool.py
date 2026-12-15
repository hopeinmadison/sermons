"""Make a video of a sermon's picture over its audio."""

from __future__ import annotations

from pathlib import Path

from kit import media


def run(job) -> dict:
    recording, picture, settings = job.needs["recording"], job.needs["picture"], job.settings
    if recording["kind"] == "video":
        job.log("the recording is already a video, so it is the sermon's video as it is")
        return {"video": {"file": recording["file"]}}
    if picture.get("file"):
        still = Path(picture["file"])
    else:
        mime, data = media.fetch(picture["url"])
        still = job.folder / f"picture.{mime.rpartition('/')[2].replace('jpeg', 'jpg')}"
        still.write_bytes(data)
    width, height = int(settings["width"]), int(settings["height"])
    fit = (f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
           f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,format=yuv420p")
    target = job.work / "video.mp4"
    length = media.probe(Path(recording["file"]))["duration"]
    # The picture is read once a second and repeated up to the video's rate, which is more
    # than twice as fast as reading it at the full rate and gives the same picture. The
    # length is given outright: left to stop "when the audio ends", a picture read this
    # slowly runs some seconds past it.
    media.ffmpeg("-loop", "1", "-framerate", "1", "-i", still, "-i", recording["file"],
                 "-map", "0:v", "-map", "1:a", "-vf", fit, "-r", str(settings["rate"]),
                 "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage",
                 "-g", str(max(1, round(settings["rate"] * settings["keyframe_seconds"]))),
                 "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-t", f"{length:.2f}", "-movflags", "+faststart", target)
    made = media.probe(target)  # stops here if what was written does not play
    if abs(made["duration"] - length) > 2:
        raise media.MediaError(f"the video came out {made['duration']:.0f} seconds long, and the audio is {length:.0f}.")
    return {"video": {"file": str(target)}}
