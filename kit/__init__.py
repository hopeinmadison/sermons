"""Sermon Kit: one church's sermon data, and the tasks, tools and flows that work on it.

Paths only. Everything else asks for them from here.
"""

import os
from pathlib import Path

# The copy of the kit this code is in: contracts/, tools/ and the code itself.
KIT = Path(__file__).resolve().parent.parent

# One church's folder: church.toml, config/, flows/, data/ and the rest. The kit sits in
# the same folder in a church's own repository. KIT_HOME points at another church's
# folder instead, so several churches can be tried from one copy of the kit.
ROOT = Path(os.environ.get("KIT_HOME") or KIT).resolve()

DATA = ROOT / "data"
SERMON_DIR = DATA / "sermons"
TRANSCRIPT_DIR = DATA / "transcripts"
PICTURE_DIR = DATA / "pictures"
CONFIG = ROOT / "config"
RESOURCES = ROOT / "resources"
FLOWS = ROOT / "flows"
WORK = ROOT / "work"  # recordings and working files; never committed
DIST = ROOT / "dist"

CONTRACTS = KIT / "contracts"

# The data format this code reads and writes. data/kit.json records it.
FORMAT = 2


def tool_folders() -> list[Path]:
    """Where tools are looked for: the kit's own, then the church's. In a church's own
    repository these are the same folder."""
    folders = [KIT / "tools"]
    if (ROOT / "tools").resolve() != folders[0].resolve():
        folders.append(ROOT / "tools")
    return folders
