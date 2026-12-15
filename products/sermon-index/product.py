"""The Sermon Indexer: the church's sermon website, built from its sermon data."""

from __future__ import annotations

from .build import build as build_site


def build(job) -> None:
    build_site(job.base, run_pagefind=job.search)
