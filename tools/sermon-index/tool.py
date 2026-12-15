"""The Sermon Indexer: build the church's sermon website."""

from __future__ import annotations

from .build import build  # `uv run kit build` calls this


def run_all(job) -> dict:
    build(str(job.args.get("base") or "/"))
    return {}
