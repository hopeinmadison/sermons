"""Whisper, run on this machine with faster-whisper.

Uses a graphics card when CUDA is available (`uv sync --extra transcribe --extra gpu`),
otherwise the processor.
"""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path


def _add_cuda_dlls() -> None:
    """Make pip-installed cuBLAS/cuDNN DLLs loadable on Windows."""
    if os.name != "nt":
        return
    for pkg in ("nvidia.cublas", "nvidia.cudnn"):
        try:
            spec = importlib.util.find_spec(pkg)
        except ModuleNotFoundError:
            continue
        if not spec or not spec.submodule_search_locations:
            continue
        bin_dir = Path(list(spec.submodule_search_locations)[0]) / "bin"
        if bin_dir.is_dir():
            os.add_dll_directory(str(bin_dir))
            os.environ["PATH"] = f"{bin_dir}{os.pathsep}{os.environ['PATH']}"


def load_model(model_name: str, device: str):
    _add_cuda_dlls()
    import ctranslate2
    from faster_whisper import BatchedInferencePipeline, WhisperModel

    if device == "auto":
        device = "cuda" if ctranslate2.get_cuda_device_count() > 0 else "cpu"
    compute_type = "float16" if device == "cuda" else "int8"
    print(f"loading {model_name} on {device} ({compute_type})", flush=True)
    model = WhisperModel(model_name, device=device, compute_type=compute_type)
    return BatchedInferencePipeline(model), device


def sentences(words: list[tuple[float, float, str]], max_chars: int = 400) -> list[list]:
    """Regroup word timings into sentence-sized segments: [start, end, text]."""
    rows: list[list] = []
    current: list[tuple[float, float, str]] = []

    def flush() -> None:
        text = "".join(w[2] for w in current).strip()
        if text:
            rows.append([round(current[0][0], 2), round(current[-1][1], 2), text])
        current.clear()

    for i, word in enumerate(words):
        current.append(word)
        token = word[2].strip()
        length = sum(len(w[2]) for w in current)
        nxt = words[i + 1][2].strip() if i + 1 < len(words) else ""
        ends_sentence = token.endswith((".", "?", "!", '."', '?"', '!"')) and not token.endswith("...")
        # Don't split on abbreviations/initials like "Dr." or "v." followed by lowercase.
        if (ends_sentence and length >= 40 and (not nxt or not nxt[0].islower())) or (
            length >= max_chars and token.endswith((",", ";", ":", "..."))
        ) or length >= max_chars * 2:
            flush()
    if current:
        flush()
    return rows


class Whisper:
    def __init__(self, model: str, device: str = "auto", batch_size: int | None = None):
        self.model = model
        self.pipeline, self.device = load_model(model, device)
        self.batch_size = batch_size or (8 if self.device == "cuda" else 4)

    def transcribe(self, recording, prompt: str = "", language: str = "en") -> dict:
        """{"duration": seconds, "segments": [[start, end, text], ...]}, each segment
        about a sentence long. `recording` is an audio or a video file."""
        segments, info = self.pipeline.transcribe(
            str(recording),
            language=language,
            batch_size=self.batch_size,
            initial_prompt=prompt or None,
            vad_filter=True,
            word_timestamps=True,
        )
        words = [(w.start, w.end, w.word) for s in segments for w in (s.words or [])]
        return {"duration": round(info.duration, 2), "segments": sentences(words)}
